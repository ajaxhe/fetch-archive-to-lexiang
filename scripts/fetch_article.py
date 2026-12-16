#!/usr/bin/env python3
"""Fetch a paywall article by extracting Chrome cookies and using them in Playwright.

Supports two browser modes:
1. **CDP mode** (--cdp, recommended for Cloudflare-protected or login-required sites):
   Connects to the user's real Chrome browser via Chrome DevTools Protocol (CDP)
   on port 9222. This completely bypasses Google's anti-automation detection and
   Cloudflare's bot detection because it IS the user's real Chrome — with full
   login state (cookies, localStorage, etc.).
   Requires Chrome to be running with --remote-debugging-port=9222.
   Automatically detects and waits for Cloudflare JS challenges.

2. **Cookie injection mode** (default):
   Reads cookies from Chrome's cookie database and injects them into a fresh
   Playwright browser context. Works for most sites but Google login pages
   and Cloudflare-protected sites may detect the automation and block it.

Image handling:
   Downloaded images are automatically inspected for format mismatches
   (e.g. WebP served as .png, SVG served as .png) and converted to real
   PNG for maximum compatibility with PDF generators and document editors.

Usage:
    # CDP mode (for OpenAI, LinkedIn, Cloudflare-protected sites)
    python fetch_article.py fetch <URL> --output-dir <dir> --cdp

    # Cookie injection mode (default, for Substack etc.)
    python fetch_article.py fetch <URL> --output-dir <dir>
"""
from __future__ import annotations

import argparse
import asyncio
import hashlib
import json
import os
import platform
import re
import shutil
import socket
import sqlite3
import subprocess
import sys
import tempfile
import urllib.parse
import urllib.request
from pathlib import Path

# CDP debugging port for connecting to real Chrome. The launcher writes the
# selected port when 9222 is occupied by an incompatible embedded browser.
_CDP_PORT_FILE = Path.home() / ".fetch_article" / "cdp_port"
try:
    _saved_cdp_port = _CDP_PORT_FILE.read_text(encoding="utf-8").strip()
except OSError:
    _saved_cdp_port = ""
CDP_PORT = int(os.environ.get("FETCH_ARTICLE_CDP_PORT") or _saved_cdp_port or "9222")

# Substack session persistence
SUBSTACK_STORAGE_DIR = Path.home() / ".substack"
SUBSTACK_STORAGE_PATH = SUBSTACK_STORAGE_DIR / "storage_state.json"


# ── CDP helper functions ──────────────────────────────────────────────

def _find_chrome_executable() -> str | None:
    """Find the Chrome/Chromium executable on the current system."""
    if platform.system() == "Darwin":
        candidates = [
            "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
            "/Applications/Chromium.app/Contents/MacOS/Chromium",
        ]
    elif platform.system() == "Windows":
        candidates = [
            os.path.expandvars(r"%ProgramFiles%\Google\Chrome\Application\chrome.exe"),
            os.path.expandvars(r"%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe"),
            os.path.expandvars(r"%LocalAppData%\Google\Chrome\Application\chrome.exe"),
        ]
    else:
        candidates = ["/usr/bin/google-chrome", "/usr/bin/chromium"]
        found = shutil.which("google-chrome") or shutil.which("chromium")
        if found:
            candidates.insert(0, found)
    for path in candidates:
        if os.path.isfile(path):
            return path
    return None


def _get_chrome_user_data_dir() -> str:
    """Return the user's default Chrome profile directory."""
    if platform.system() == "Darwin":
        default_dir = Path.home() / "Library" / "Application Support" / "Google" / "Chrome"
    elif platform.system() == "Windows":
        default_dir = Path(os.environ.get("LOCALAPPDATA", "")) / "Google" / "Chrome" / "User Data"
    else:
        default_dir = Path.home() / ".config" / "google-chrome"
    if default_dir.exists():
        return str(default_dir)
    fallback = Path.home() / ".fetch_article" / "chrome_user_data"
    fallback.mkdir(parents=True, exist_ok=True)
    return str(fallback)


def _is_chrome_running() -> bool:
    """Check if Chrome is currently running."""
    try:
        if platform.system() == "Darwin":
            result = subprocess.run(["pgrep", "-f", "Google Chrome"], capture_output=True, timeout=5)
            return result.returncode == 0
        elif platform.system() == "Windows":
            result = subprocess.run(["tasklist", "/FI", "IMAGENAME eq chrome.exe"], capture_output=True, text=True, timeout=5)
            return "chrome.exe" in result.stdout
        else:
            result = subprocess.run(["pgrep", "-f", "chrome"], capture_output=True, timeout=5)
            return result.returncode == 0
    except Exception:
        return False


_chrome_process: subprocess.Popen | None = None


def _cdp_list_targets(port: int = CDP_PORT) -> list[dict]:
    """List CDP targets via Chrome DevTools HTTP API."""
    with urllib.request.urlopen(f"http://127.0.0.1:{port}/json/list", timeout=5) as resp:
        return json.loads(resp.read())


def _cdp_ensure_seed_tab(port: int = CDP_PORT) -> bool:
    """Ensure at least one page target exists before connect_over_cdp.

    Playwright fails with 'Browser context management is not supported' when
    the CDP Chrome instance has zero open tabs (common after all tabs closed).
    """
    try:
        targets = _cdp_list_targets(port)
    except Exception:
        return False
    if any(t.get("type") == "page" for t in targets):
        return False
    req = urllib.request.Request(
        f"http://127.0.0.1:{port}/json/new?about:blank",
        method="PUT",
    )
    with urllib.request.urlopen(req, timeout=10) as resp:
        json.loads(resp.read())
    print("📄 已创建 CDP 种子标签页（connect_over_cdp 需要至少一个 page target）")
    return True


def _cdp_profile_dir() -> str:
    return str(Path.home() / ".fetch_article" / "chrome_cdp_profile")


def _sync_cookies_to_cdp_profile() -> None:
    """Copy cookies from daily Chrome profile into the CDP profile."""
    cdp_profile_dir = _cdp_profile_dir()
    real_chrome_dir = _get_chrome_user_data_dir()
    real_cookies = Path(real_chrome_dir) / "Default" / "Cookies"
    cdp_cookies = Path(cdp_profile_dir) / "Default" / "Cookies"
    if real_cookies.exists():
        os.makedirs(str(cdp_cookies.parent), exist_ok=True)
        try:
            shutil.copy2(str(real_cookies), str(cdp_cookies))
            print("🍪 已同步日常 Chrome 的 cookies 到 CDP profile")
        except Exception as e:
            print(f"⚠️  Cookies 同步失败: {e}")


def _launch_cdp_chrome_via_open(port: int = CDP_PORT) -> bool:
    """Launch CDP Chrome via macOS open (survives Agent shell termination)."""
    cdp_profile_dir = _cdp_profile_dir()
    os.makedirs(cdp_profile_dir, exist_ok=True)
    _sync_cookies_to_cdp_profile()

    if platform.system() == "Darwin":
        cmd = [
            "open", "-na", "Google Chrome", "--args",
            f"--remote-debugging-port={port}",
            f"--user-data-dir={cdp_profile_dir}",
            "--no-first-run",
            "--no-default-browser-check",
            "--disable-default-apps",
        ]
        print(f"🚀 通过 open 启动 CDP Chrome (profile: {cdp_profile_dir})")
        subprocess.run(cmd, check=False)
        return True

    chrome_path = _find_chrome_executable()
    if not chrome_path:
        print("❌ 未找到系统 Chrome 浏览器")
        return False
    cmd = [
        chrome_path,
        f"--remote-debugging-port={port}",
        f"--user-data-dir={cdp_profile_dir}",
        "--no-first-run",
        "--no-default-browser-check",
        "--disable-default-apps",
    ]
    print(f"🚀 启动 CDP Chrome (profile: {cdp_profile_dir})")
    global _chrome_process
    _chrome_process = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    return True


async def _ensure_chrome_cdp(port: int = CDP_PORT) -> bool:
    """Ensure Chrome is running with CDP enabled on the given port.

    macOS Chrome REQUIRES a non-default --user-data-dir for CDP to work.
    Using the default dir will silently skip the CDP port. We always use
    a dedicated CDP profile directory (~/.fetch_article/chrome_cdp_profile).

    If Chrome is already listening on the port, returns True immediately.
    Otherwise, launches Chrome with --remote-debugging-port.
    """
    global _chrome_process

    # Check if port is already in use
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        sock.settimeout(1)
        sock.connect(("127.0.0.1", port))
        sock.close()
        print(f"✅ Chrome 已在端口 {port} 运行，直接连接")
        return True
    except (ConnectionRefusedError, OSError):
        pass
    finally:
        sock.close()

    # Prefer start-cdp-chrome.sh / open -a so Chrome survives Agent shell exit.
    start_script = Path.home() / ".fetch_article" / "start-cdp-chrome.sh"
    if start_script.exists():
        print(f"🚀 调用 {start_script} 启动 CDP Chrome...")
        subprocess.run(["bash", str(start_script)], check=False)
    else:
        if not _launch_cdp_chrome_via_open(port):
            return False

    # Wait for CDP port
    for _ in range(30):
        await asyncio.sleep(1)
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(1)
            sock.connect(("127.0.0.1", port))
            sock.close()
            print(f"✅ Chrome CDP 就绪 (port {port})")
            return True
        except (ConnectionRefusedError, OSError):
            pass
        finally:
            sock.close()

    # Read stderr for clues
    if _chrome_process and _chrome_process.poll() is not None:
        stderr_out = _chrome_process.stderr.read().decode(errors="replace") if _chrome_process.stderr else ""
        if stderr_out:
            print(f"❌ Chrome 启动失败:\n{stderr_out[:500]}")

    print("❌ Chrome CDP 启动超时（30s 内端口未就绪）")
    return False


async def _create_cdp_context(playwright, strict_cdp: bool = False):
    """Connect to CDP Chrome on port 9222 and return (browser, context, page).

    When strict_cdp=True (--cdp flag), never fall back to Playwright's bundled
    'Google Chrome for Testing' (no login state). Re-raise on failure instead.
    """
    os.environ.setdefault("PW_CHROMIUM_DISABLE_DOWNLOAD_BEHAVIOR", "1")

    launched = await _ensure_chrome_cdp(CDP_PORT)
    if launched:
        seed_created = _cdp_ensure_seed_tab(CDP_PORT)
        try:
            browser = await playwright.chromium.connect_over_cdp(
                f"http://127.0.0.1:{CDP_PORT}"
            )
            if browser.contexts:
                context = browser.contexts[0]
                print("🔗 已连接到 CDP Chrome（复用已有上下文，将新开标签页抓取）")
            else:
                context = await browser.new_context(viewport={"width": 1440, "height": 900})
                print("🔗 已连接到 CDP Chrome（新建上下文）")
            if seed_created and context.pages:
                page = context.pages[-1]
                print("📄 复用刚创建的 CDP 种子标签页")
            else:
                page = await context.new_page()
            return browser, context, page
        except Exception as e:
            print(f"⚠️  CDP 连接失败: {str(e)[:200]}")
            if strict_cdp:
                raise RuntimeError(
                    "CDP 连接失败，已禁止回退到 Playwright Testing Chrome（无登录态）。\n"
                    "请确认：① CDP Chrome 在 9222 端口运行（~/.fetch_article/start-cdp-chrome.sh）\n"
                    "② 在 CDP Chrome 窗口（非日常 Chrome）中登录目标网站\n"
                    f"原始错误: {e}"
                ) from e
            print("🔄 回退到 Playwright Chromium + Chrome Cookie 注入模式...")

    if strict_cdp:
        raise RuntimeError(
            "无法启动或连接 CDP Chrome（端口 9222）。\n"
            "请先运行: ~/.fetch_article/start-cdp-chrome.sh\n"
            "然后在 CDP Chrome 窗口中登录目标网站后再重试。"
        )

    # Fallback: use Playwright's bundled Chromium with cookie injection
    browser = await playwright.chromium.launch(
        headless=False,
        args=[
            "--disable-blink-features=AutomationControlled",
            "--no-first-run",
            "--no-default-browser-check",
        ],
    )
    context = await browser.new_context(viewport={"width": 1440, "height": 900})
    
    # Inject cookies from real Chrome for common Substack domains
    for domain in ["substack.com", "creatoreconomy.so", "sachinrekhi.com", "speedrun.substack.com"]:
        try:
            cookies = get_chrome_cookies_for_domain(domain)
            if cookies:
                await context.add_cookies(cookies)
                print(f"🍪 已注入 {domain} 的 {len(cookies)} 个 cookies")
        except Exception:
            pass
    
    page = await context.new_page()
    print("🔗 已启动 Playwright Chromium（Cookie 注入回退模式）")
    return browser, context, page


# ── Cookie extraction functions ───────────────────────────────────────

def get_chrome_cookies_for_domain(domain: str) -> list[dict]:
    """Extract cookies for a domain from Chrome's cookie database.
    
    On macOS, Chrome encrypts cookies with the Keychain.
    We use a simpler approach: copy the Cookies db and read what we can,
    or use the `security` command to decrypt.
    """
    chrome_dir = Path.home() / "Library/Application Support/Google/Chrome/Default"
    cookies_db = chrome_dir / "Cookies"

    if not cookies_db.exists():
        print(f"❌ Chrome Cookies 数据库不存在: {cookies_db}")
        return []

    # Copy the database (Chrome locks it while running)
    tmp_db = Path(tempfile.mktemp(suffix=".db"))
    shutil.copy2(cookies_db, tmp_db)

    try:
        conn = sqlite3.connect(str(tmp_db))
        cursor = conn.cursor()

        # Query cookies for the domain
        cursor.execute(
            """SELECT host_key, name, path, encrypted_value, value, 
                      is_secure, is_httponly, expires_utc, samesite
               FROM cookies 
               WHERE host_key LIKE ? OR host_key LIKE ?""",
            (f"%{domain}%", f"%.{domain}%"),
        )

        rows = cursor.fetchall()
        conn.close()

        if not rows:
            print(f"⚠️  未找到 {domain} 的 cookies")
            return []

        # On macOS, cookies are encrypted. We need to decrypt them.
        # Get the Chrome Safe Storage key from Keychain
        try:
            result = subprocess.run(
                [
                    "security",
                    "find-generic-password",
                    "-s",
                    "Chrome Safe Storage",
                    "-w",
                ],
                capture_output=True,
                text=True,
            )
            safe_storage_key = result.stdout.strip()
        except Exception:
            safe_storage_key = None

        cookies = []
        if safe_storage_key:
            # Decrypt cookies using the safe storage key
            import hashlib as hl

            # Derive the key using PBKDF2
            from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
            from cryptography.hazmat.primitives import hashes
            from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

            kdf = PBKDF2HMAC(
                algorithm=hashes.SHA1(),
                length=16,
                salt=b"saltysalt",
                iterations=1003,
            )
            derived_key = kdf.derive(safe_storage_key.encode("utf-8"))

            for row in rows:
                host_key, name, path, encrypted_value, value, is_secure, is_httponly, expires_utc, samesite = row

                if value:
                    # Unencrypted cookie
                    cookie_value = value
                elif encrypted_value and encrypted_value[:3] == b"v10":
                    # Decrypt v10 encrypted cookie
                    try:
                        iv = b" " * 16
                        cipher = Cipher(algorithms.AES(derived_key), modes.CBC(iv))
                        decryptor = cipher.decryptor()
                        decrypted = decryptor.update(encrypted_value[3:]) + decryptor.finalize()
                        # Remove PKCS7 padding
                        padding_len = decrypted[-1]
                        cookie_value = decrypted[:-padding_len].decode("utf-8")
                    except Exception as e:
                        continue
                else:
                    continue

                # Convert Chrome timestamp to Unix (Chrome uses microseconds since 1601-01-01)
                if expires_utc > 0:
                    expires = (expires_utc / 1_000_000) - 11644473600
                else:
                    expires = -1

                same_site_map = {0: "None", 1: "Lax", 2: "Strict", -1: "None"}
                
                cookies.append({
                    "name": name,
                    "value": cookie_value,
                    "domain": host_key,
                    "path": path,
                    "secure": bool(is_secure),
                    "httpOnly": bool(is_httponly),
                    "sameSite": same_site_map.get(samesite, "None"),
                    "expires": expires if expires > 0 else -1,
                })

        print(f"🍪 提取到 {len(cookies)} 个 {domain} cookies")
        return cookies

    finally:
        tmp_db.unlink(missing_ok=True)


def _is_substack_site(url: str) -> bool:
    """Check if the URL belongs to a Substack-hosted site."""
    parsed = urllib.parse.urlparse(url)
    hostname = parsed.hostname or ""
    # Known Substack domains
    substack_domains = [
        "substack.com",
        "a16z.news",
        "www.a16z.news",
        "latent.space",
        "www.latent.space",
        "lennysnewsletter.com",
        "www.lennysnewsletter.com",
        "creatoreconomy.so",
        "sachinrekhi.com",
        "www.sachinrekhi.com",
        "speedrun.substack.com",
    ]
    # Check direct match or *.substack.com pattern
    for d in substack_domains:
        if hostname == d or hostname.endswith(f".{d}"):
            return True
    if "substack.com" in hostname:
        return True
    return False


async def _detect_substack_page(page) -> bool:
    """Detect Substack custom domains after load, not just by hostname allowlist."""
    try:
        return bool(
            await page.evaluate(
                """() => {
                    if (!document.querySelector('.available-content')) return false;
                    if (document.querySelector(
                        'img[src*="substackcdn.com"], link[href*="substackcdn.com"], link[href*="substack.com"]'
                    )) return true;
                    const gen = document.querySelector('meta[name="generator"]');
                    if (gen && /substack/i.test(gen.getAttribute('content') || '')) return true;
                    return !!document.querySelector('script[src*="substack"], [class*="substack"]');
                }"""
            )
        )
    except Exception:
        return False


def _is_wechat_article(url: str) -> bool:
    """Check if the URL is a WeChat Official Account (微信公众号) article."""
    parsed = urllib.parse.urlparse(url)
    hostname = parsed.hostname or ""
    return hostname in ("mp.weixin.qq.com", "weixin.qq.com")


def _is_dedao_article(url: str) -> bool:
    """Check if the URL is a Dedao (得到) article."""
    parsed = urllib.parse.urlparse(url)
    hostname = parsed.hostname or ""
    return "dedao.cn" in hostname


async def _paywall_login_block_reason(page) -> str:
    """Return a reason when the page is still a login/paywall preview.

    Empty string means the visible page can be archived. A reason means the
    caller must stop without writing source.md and without retrying.
    """
    try:
        reason = await page.evaluate(
            """() => {
                const body = document.body ? (document.body.innerText || '') : '';
                const state = window.__INITIAL_STATE__;
                const packet = state && state.packetInfo;
                if (packet && packet.has_authority === false) {
                    return '得到 has_authority=false，当前只是预览';
                }
                if (/剩余\\s*\\d+%/.test(body) && body.includes('继续学习')) {
                    return '正文标注剩余百分比并要求继续学习';
                }
                if (body.includes('登录后继续学习') && /验证码|扫码登录/.test(body)) {
                    return '页面停在登录墙';
                }
                return '';
            }"""
        )
    except Exception:
        return ""
    return reason or ""


def _is_webflow_blog(url: str) -> bool:
    """Check if the URL is a Webflow-based blog (claude.com, anthropic.com).

    These sites use `.u-rich-text-blog` or `.w-richtext` containers,
    which are NOT matched by the generic content selectors. Requires
    site-specific selector handling.
    """
    parsed = urllib.parse.urlparse(url)
    hostname = parsed.hostname or ""
    return any(d in hostname for d in ("claude.com", "anthropic.com"))


# Known Cloudflare-protected domains that typically require CDP mode
_CLOUDFLARE_DOMAINS = {
    "openai.com",
    "platform.openai.com",
    "chatgpt.com",
}


def _is_cloudflare_likely(url: str) -> bool:
    """Check if the URL belongs to a site known to use Cloudflare protection.

    These sites will typically fail with cookie-injection mode and need CDP.
    """
    parsed = urllib.parse.urlparse(url)
    hostname = parsed.hostname or ""
    for cf_domain in _CLOUDFLARE_DOMAINS:
        if hostname == cf_domain or hostname.endswith(f".{cf_domain}"):
            return True
    return False


async def _check_substack_login(page) -> dict:
    """Check Substack login status by examining the page header.
    
    Returns:
        dict with keys:
        - logged_in (bool): True if user avatar is found (not "sign in" button)
        - has_paywall (bool): True if paywall is detected
        - content_length (int): length of visible article content
        - detail (str): human-readable status
    """
    result = await page.evaluate("""() => {
        // --- Login detection ---
        // Logged-in: top-right shows user avatar image inside a button/link
        // Not logged-in: shows "Sign in" button/link
        const signInBtn = document.querySelector(
            'a[href*="sign-in"], a[href*="signin"], a[href*="/login"], ' +
            '[data-testid="sign-in-button"], .login-button'
        );
        // Broader text search for "sign in" in the header area
        let hasSignInText = false;
        const headerLinks = document.querySelectorAll('header a, nav a, .navbar a, .pencraft a, button');
        for (const link of headerLinks) {
            const text = (link.innerText || '').trim().toLowerCase();
            if (text === 'sign in' || text === 'login' || text === 'log in') {
                hasSignInText = true;
                break;
            }
        }
        
        // Check for user avatar (indicates logged in)
        const avatarImg = document.querySelector(
            '.user-indicator img, .navbar-right img[class*="avatar"], ' +
            'header img.user-icon, button img[class*="avatar"], ' +
            '.pencraft img[class*="profile"], img.navbar-profile-image, ' +
            '.substack-account img'
        );
        // Also check for profile dropdown button (common in Substack)
        const profileBtn = document.querySelector(
            'button[aria-label*="profile"], button[aria-label*="account"], ' +
            'button[aria-label*="menu"], .profile-button'
        );
        
        // Broader avatar check: any small circular img in header/nav area
        let hasAvatarInHeader = false;
        const headerImgs = document.querySelectorAll('header img, nav img, .navbar img, .pencraft img');
        for (const img of headerImgs) {
            const w = img.naturalWidth || img.width || 0;
            const h = img.naturalHeight || img.height || 0;
            const src = img.src || '';
            // Avatar images are typically small and square-ish, from substackcdn
            if (src.includes('substackcdn') && w > 0 && w <= 100 && h > 0 && h <= 100) {
                hasAvatarInHeader = true;
                break;
            }
            // Or any small image that looks like a profile pic
            if (w > 16 && w <= 60 && h > 16 && h <= 60 && !src.includes('logo') && !src.includes('icon')) {
                hasAvatarInHeader = true;
                break;
            }
        }
        
        const loggedIn = (!!avatarImg || !!profileBtn || hasAvatarInHeader) && !signInBtn && !hasSignInText;
        
        // --- Paywall detection ---
        const paywallEl = document.querySelector('[data-testid="paywall"], .paywall, .paywall-title');
        const body = document.body.innerText;
        const hasPaywall = !!paywallEl ||
            body.includes('This post is for paid subscribers') ||
            body.includes('This post is for paying subscribers') ||
            body.includes('Subscribe to read') ||
            body.includes('Upgrade to paid');
        
        // --- Content length ---
        const contentEl = document.querySelector('.available-content, .post-content, article .body, article');
        const contentLength = contentEl ? contentEl.innerText.length : 0;
        
        return {
            loggedIn,
            hasSignIn: !!signInBtn || hasSignInText,
            hasAvatar: !!avatarImg || !!profileBtn || hasAvatarInHeader,
            hasPaywall,
            contentLength,
        };
    }""")
    
    if result["loggedIn"]:
        detail = f"✅ 已登录（检测到用户头像），内容 {result['contentLength']} 字符"
        if result["hasPaywall"]:
            detail += "，但仍检测到付费墙（可能需要付费订阅）"
    elif result["hasSignIn"]:
        detail = "❌ 未登录（检测到 Sign in 按钮）"
    else:
        detail = f"⚠️  登录状态不确定（无头像也无登录按钮），内容 {result['contentLength']} 字符"
    
    return {
        "logged_in": result["loggedIn"],
        "has_paywall": result["hasPaywall"],
        "content_length": result["contentLength"],
        "detail": detail,
    }


async def _guide_substack_login(page, browser, context, url: str) -> tuple:
    """Guide user through Substack login process.
    
    Closes the headless browser and reopens in visible mode for login.
    Returns (new_browser, new_context, new_page) after successful login.
    """
    print("\n" + "=" * 60)
    print("🔐 Substack 登录引导")
    print("=" * 60)
    print("检测到您尚未登录 Substack。需要登录才能查看付费文章全文。")
    print("")
    print("即将打开可见浏览器窗口，请完成以下操作：")
    print("  1. 在浏览器中点击右上角 'Sign in' 登录您的 Substack 账号")
    print("  2. 确保登录的账号有该文章的付费订阅权限")
    print("  3. 登录成功后，页面右上角应显示您的头像（而非 'Sign in' 按钮）")
    print("  4. 回到终端，输入 'y' 确认登录成功")
    print("")
    print("⚠️  重要：请等待登录完全成功后再确认！")
    print("=" * 60)
    
    # Close headless browser and reopen in visible mode
    await browser.close()
    
    from playwright.async_api import async_playwright
    pw = await async_playwright().__aenter__()
    new_browser = await pw.chromium.launch(headless=False)
    new_context = await new_browser.new_context(
        viewport={"width": 1280, "height": 900},
        user_agent=(
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/131.0.0.0 Safari/537.36"
        ),
    )
    new_page = await new_context.new_page()
    
    print("\n📥 正在打开页面...")
    try:
        await new_page.goto(url, wait_until="networkidle", timeout=60000)
    except Exception as e:
        print(f"⚠️  页面加载超时，继续: {e}")
        await new_page.wait_for_timeout(5000)
    
    # Wait for user confirmation
    max_attempts = 5
    for attempt in range(max_attempts):
        try:
            user_input = await asyncio.get_event_loop().run_in_executor(
                None, lambda: input("\n⏳ 登录完成后请输入 'y' 确认（输入 'q' 取消）: ")
            )
        except (EOFError, KeyboardInterrupt):
            print("\n⚠️  stdin 不可用，等待 30 秒后自动检测...")
            await new_page.wait_for_timeout(30000)
            user_input = "y"
        
        user_input = user_input.strip().lower()
        if user_input == "q":
            print("❌ 用户取消登录，将尝试抓取当前可见内容")
            break
        
        if user_input == "y":
            # Reload the target page to check login status
            print("🔄 正在重新加载页面并验证登录状态...")
            try:
                await new_page.goto(url, wait_until="networkidle", timeout=60000)
            except Exception:
                await new_page.wait_for_timeout(5000)
            await new_page.wait_for_timeout(3000)
            
            login_status = await _check_substack_login(new_page)
            print(f"   {login_status['detail']}")
            
            if login_status["logged_in"]:
                print("✅ 登录验证通过！正在保存登录态...")
                # Save storage state for future sessions
                SUBSTACK_STORAGE_DIR.mkdir(parents=True, exist_ok=True)
                await new_context.storage_state(path=str(SUBSTACK_STORAGE_PATH))
                print(f"💾 登录态已缓存到 {SUBSTACK_STORAGE_PATH}")
                break
            else:
                remaining = max_attempts - attempt - 1
                if remaining > 0:
                    print(f"⚠️  登录验证未通过。请确认已在浏览器中成功登录（还有 {remaining} 次确认机会）")
                else:
                    print("⚠️  多次验证未通过，将尝试抓取当前可见内容")
        else:
            print("请输入 'y' 确认登录成功，或 'q' 取消")
    
    return new_browser, new_context, new_page, pw


async def _wait_for_cloudflare(page, max_wait: int = 30) -> bool:
    """Detect and wait for Cloudflare challenge/interstitial pages to resolve.

    Cloudflare JS challenges typically show a "Just a moment..." title or
    a turnstile CAPTCHA widget.  When the user's real Chrome is connected
    via CDP, the challenge usually auto-resolves in 5-15 seconds.

    Returns True if a challenge was detected (and hopefully resolved).
    """
    for attempt in range(max_wait // 2):
        is_cf = await page.evaluate("""() => {
            const title = document.title.toLowerCase();
            // Cloudflare interstitial titles
            if (title.includes('just a moment') ||
                title.includes('attention required') ||
                title.includes('checking your browser') ||
                title.includes('请稍候')) return true;
            // Cloudflare-specific elements
            if (document.querySelector('#challenge-running, #challenge-stage, .cf-turnstile, #cf-challenge-running'))
                return true;
            // Very short body text (likely a challenge, not real content)
            const bodyLen = (document.body && document.body.innerText) ? document.body.innerText.length : 0;
            if (bodyLen < 200 && (title === '' || title.includes('moment'))) return true;
            return false;
        }""")
        if not is_cf:
            if attempt > 0:
                print(f"✅ Cloudflare challenge 已通过（等待 {attempt * 2}s）")
            return attempt > 0
        if attempt == 0:
            print("🛡️  检测到 Cloudflare challenge，等待自动验证...")
        await page.wait_for_timeout(2000)

    print("⚠️  Cloudflare challenge 等待超时，尝试继续提取内容")
    return True


def _convert_image_format(img_path: Path) -> bool:
    """Detect real image format and convert WebP/SVG to PNG if necessary.

    Many sites (e.g. OpenAI) serve WebP images but the URL path ends with
    .png/.jpg, causing PyMuPDF and other tools to fail.  This function
    inspects the actual file header and converts if needed.

    Returns True if conversion was performed.
    """
    if not img_path.exists():
        return False

    # Read first few bytes to detect format
    with open(img_path, "rb") as f:
        header = f.read(32)

    is_webp = header[:4] == b"RIFF" and header[8:12] == b"WEBP"
    is_svg = header.lstrip()[:5] in (b"<?xml", b"<svg ", b"<svg\n") or b"<svg" in header[:200]

    if not is_webp and not is_svg:
        return False

    if is_webp:
        try:
            from PIL import Image
            img = Image.open(str(img_path))
            tmp_path = img_path.with_suffix(".converted.png")
            img.save(str(tmp_path), "PNG")
            os.replace(str(tmp_path), str(img_path))
            return True
        except ImportError:
            # Fallback: try sips on macOS
            if platform.system() == "Darwin":
                try:
                    tmp_path = str(img_path) + ".converted.png"
                    subprocess.run(
                        ["sips", "-s", "format", "png", str(img_path), "--out", tmp_path],
                        capture_output=True, timeout=30,
                    )
                    if os.path.isfile(tmp_path):
                        os.replace(tmp_path, str(img_path))
                        return True
                except Exception:
                    pass
        except Exception:
            pass

    if is_svg:
        # Try rendering SVG via Playwright (headless)
        try:
            import asyncio as _aio
            from playwright.async_api import async_playwright as _ap

            async def _render():
                svg_text = img_path.read_text(encoding="utf-8", errors="replace")
                html = (
                    "<!DOCTYPE html><html><head>"
                    "<style>body{margin:0;padding:0;background:white;}</style>"
                    f"</head><body>{svg_text}</body></html>"
                )
                async with _ap() as pw:
                    br = await pw.chromium.launch(headless=True)
                    pg = await br.new_page(viewport={"width": 1600, "height": 1200})
                    await pg.set_content(html)
                    await pg.wait_for_timeout(800)
                    el = await pg.query_selector("svg")
                    if el:
                        tmp = str(img_path) + ".converted.png"
                        await el.screenshot(path=tmp)
                        os.replace(tmp, str(img_path))
                    await br.close()

            _aio.get_event_loop().run_until_complete(_render())
            return True
        except Exception:
            pass

    return False


async def _prepare_every_article(page) -> None:
    """Load Every.to illustrations and drop subscription modules plus animation fragments.

    Every.to stories mix the article with companion subscription cards and
    multi-layer hero/scene animations. Those cards glue their CTA onto the next
    paragraph, and the animation layers download as dozens of small crops or
    blob: URLs. The readable illustrations are the finished-ink assets, which
    are at least about 1024px on the long side once the page has been scrolled.
    """
    host = urllib.parse.urlparse(page.url or "").hostname or ""
    if host != "every.to" and not host.endswith(".every.to"):
        return
    print("📰 Every.to：滚动加载插图，并去掉订阅模块与动画碎图")
    try:
        await page.set_viewport_size({"width": 1280, "height": 900})
    except Exception:
        pass
    await page.evaluate("""async () => {
        const delay = ms => new Promise(r => setTimeout(r, ms));
        const height = Math.max(
            document.body.scrollHeight || 0,
            document.documentElement.scrollHeight || 0
        );
        for (let y = 0; y < height; y += 700) {
            window.scrollTo(0, y);
            await delay(180);
        }
        window.scrollTo(0, 0);
        await delay(500);
        document.querySelectorAll(
            '.companion-module-box, .article-module-entry, .growth-every-ad, ' +
            '.growth-catalog-ad, .growth-entry, .growth-catalog-intro, .scene-sequence-mobile'
        ).forEach(el => el.remove());
        document.querySelectorAll('img').forEach(img => {
            const src = img.currentSrc || img.src || '';
            const w = img.naturalWidth || 0;
            if (src.startsWith('blob:') || (w > 0 && w < 700)) img.remove();
        });
    }""")


async def _scroll_page(page, is_wechat: bool = False, is_dedao: bool = False):
    """Scroll the page to trigger lazy-loaded content.
    
    For WeChat articles, uses a more thorough scrolling strategy to ensure
    all lazy-loaded images (data-src → src) are triggered.
    For Dedao (SPA), waits longer for JS rendering.
    """
    if is_wechat:
        # WeChat uses IntersectionObserver for lazy-loading images.
        # We need slower, more thorough scrolling to trigger all images.
        await page.evaluate("""async () => {
            const delay = ms => new Promise(r => setTimeout(r, ms));
            const height = document.body.scrollHeight;
            // Scroll slowly in smaller increments to trigger IntersectionObserver
            for (let i = 0; i < height; i += 300) {
                window.scrollTo(0, i);
                await delay(200);
            }
            // Scroll to bottom and wait for any remaining images
            window.scrollTo(0, document.body.scrollHeight);
            await delay(1000);
            
            // Force trigger: for any img with data-src but no real src, copy data-src to src
            const lazyImgs = document.querySelectorAll('#js_content img[data-src]');
            for (const img of lazyImgs) {
                if (!img.src || img.src === '' || img.src.includes('data:image/') || img.src.endsWith('/0')) {
                    img.src = img.getAttribute('data-src');
                }
            }
            await delay(500);
            
            window.scrollTo(0, 0);
        }""")
        await page.wait_for_timeout(3000)
    else:
        await page.evaluate("""async () => {
            const delay = ms => new Promise(r => setTimeout(r, ms));
            const height = document.body.scrollHeight;
            for (let i = 0; i < height; i += 500) {
                window.scrollTo(0, i);
                await delay(100);
            }
            window.scrollTo(0, 0);
        }""")
        await page.wait_for_timeout(2000)


def _strip_substack_archive_noise(markdown: str, author: str = "") -> str:
    """Remove Substack chrome and end matter that can leak into article containers."""
    markers = (
        "\n[Institutional AI vs Individual AI",
        "\nThis newsletter is provided for informational purposes only",
        "\n*This newsletter is provided for informational purposes only",
        "\n#### Subscribe to ",
        "\n### Subscribe to ",
    )
    positions = [markdown.find(marker) for marker in markers if markdown.find(marker) >= 0]
    if positions:
        markdown = markdown[: min(positions)]
        markdown = re.sub(
            r"\n+!\[[^\]]*\]\([^)]+\)\s*$",
            "",
            markdown.rstrip(),
        )
    # Publication nav strip rendered inside the body, e.g. "America | Tech | Opinion"
    nav_match = re.match(
        r"^\s*(?:\*\*)?[^\n|]{1,24}(?:\s*\|\s*[^\n|]{1,24}){2,}(?:\*\*)?\s*\n+",
        markdown,
    )
    if nav_match:
        markdown = markdown[nav_match.end():]
    if author:
        escaped = re.escape(author.strip())
        markdown = re.sub(
            rf"^\s*\[{escaped}\]\([^)]+\).*$\n?",
            "",
            markdown,
            count=1,
            flags=re.MULTILINE | re.IGNORECASE,
        )
    # Lenny's Newsletter fixed intro / perk / closing CTA (L041)
    markdown = re.sub(
        r"^👋\s*Hey there,\s*I[’']m Lenny\.[^\n]*(?:\n(?!\n)[^\n]*)*\n+",
        "",
        markdown,
        count=1,
    )
    markdown = re.sub(
        r"^👋\s*Hello and welcome to this week[’']s edition[^\n]*(?:\n(?!\n)[^\n]*)*\n+",
        "",
        markdown,
        count=1,
    )
    markdown = re.sub(
        r"^P\.S\.[^\n]*full free year of[^\n]*\n+",
        "",
        markdown,
        flags=re.MULTILINE,
    )
    markdown = re.sub(
        r"\nIf you[’']re finding this newsletter valuable[^\n]*\n+"
        r"(?:\n?Sincerely,?\s*\n+\n?Lenny\s*👋[^\n]*\n*)?",
        "\n",
        markdown,
        flags=re.IGNORECASE,
    )
    markdown = re.sub(
        r"\nSincerely,?\s*\n+\n?Lenny\s*👋[^\n]*\s*$",
        "\n",
        markdown,
        flags=re.IGNORECASE,
    )
    markdown = re.sub(
        r"\n\*\*If anyone in your life would benefit from this newsletter[^\n]*\n+"
        r"(?:\[[^\]]*gift subscription[^\]]*\]\([^)]+\)\n*)?"
        r"(?:[A-Za-z][A-Za-z .'-]{0,40}\s*👋\s*)?$",
        "\n",
        markdown,
        flags=re.IGNORECASE,
    )
    markdown = re.sub(
        r"\n\[Give a gift subscription\]\([^)]+\)\s*$",
        "\n",
        markdown,
        flags=re.IGNORECASE,
    )
    markdown = re.sub(
        r"\n[A-Za-z][A-Za-z .'-]{0,40}\s*👋\s*$",
        "\n",
        markdown,
    )
    return markdown.strip()


async def _extract_and_save(
    page,
    url: str,
    output_path: Path,
    images_dir: Path,
    is_wechat: bool = False,
    is_dedao: bool = False,
    is_webflow: bool = False,
    is_substack: bool = False,
    debug_screenshot: bool = False,
    capture_mode: str = "cdp",
    snapshot_sha256: str = "",
) -> str:
    """Extract article content, download images, convert to Markdown, and save.

    This is the shared extraction logic used by CDP mode, cookie-injection mode
    and the agent-browser HTML snapshot mode (--from-html).
    Returns the path to the saved source.md.
    """
    await _prepare_every_article(page)
    if debug_screenshot:
        try:
            await page.screenshot(path="/tmp/article_fetch_debug.png", full_page=False)
            print("📸 调试截图: /tmp/article_fetch_debug.png")
        except Exception:
            pass

    # Extract article content
    print("📝 正在提取文章内容...")
    article_data = await page.evaluate("""(args) => {
        const isWechat = args.isWechat;
        const isDedao = args.isDedao;
        const isWebflow = args.isWebflow;
        const isSubstack = args.isSubstack;

        // Remove style/script tags first (Webflow embeds <style> inside content containers)
        if (isWebflow) {
            document.querySelectorAll('.u-rich-text-blog style, .u-rich-text-blog script, .w-richtext style, .w-richtext script').forEach(el => el.remove());
        }

        // Remove platform chrome that leaks into the article container:
        // Substack "Read more" digest embeds (recommended posts) and
        // publication nav strips rendered inside the body (e.g. "America | Tech | Opinion").
        [
            '[class*="digestPostEmbed"]', '[class*="digest-post-embed"]',
            '[class*="readMore"]', '[class*="read-more"]',
            '[class*="recirculation"]', '[class*="relatedPosts"]',
            '[class*="related-posts"]', '[class*="subscribeWidget"]',
            '.subscription-widget-wrap',
        ].forEach(sel => document.querySelectorAll(sel).forEach(el => el.remove()));
        document.querySelectorAll('p, div, span').forEach(el => {
            if (el.querySelector('p, div, img')) return;
            const t = (el.innerText || '').trim();
            if (!t || t.length > 120 || /[.!?。！？]$/.test(t)) return;
            const parts = t.split('|').map(s => s.trim());
            if (parts.length >= 3 && parts.every(s => s.length > 0 && s.length <= 24 && !/[ ]{2,}/.test(s))) {
                el.remove();
            }
        });

        // Lenny's Newsletter fixed intro / perk P.S. / closing CTA (L041).
        // Must strip in DOM before markdown conversion; bilingual validation
        // forbids deleting source paragraphs later.
        const lennyNoiseRe = /^(👋\\s*Hey there,\\s*I[’']m Lenny|👋\\s*Hello and welcome to this week[’']s edition|P\\.S\\.[^\\n]{0,80}full free year of|If you[’']re finding this newsletter valuable|If anyone in your life would benefit from this newsletter)/i;
        const sincerelyRe = /^Sincerely,?\\s*$/i;
        const authorWaveRe = /^[A-Za-z][A-Za-z .'-]{0,40}\\s*👋\\s*$/;
        const giftLinkRe = /^Give a gift subscription/i;
        document.querySelectorAll('p, div, a').forEach(el => {
            if (el.querySelector('p, div, img')) return;
            const t = (el.innerText || '').replace(/\\s+/g, ' ').trim();
            if (!t) return;
            if (lennyNoiseRe.test(t) || giftLinkRe.test(t)) {
                el.remove();
                return;
            }
            if (sincerelyRe.test(t) || authorWaveRe.test(t)) {
                const n = el.nextElementSibling;
                el.remove();
                if (n) {
                    const nt = (n.innerText || '').replace(/\\s+/g, ' ').trim();
                    if (authorWaveRe.test(nt) && nt.length < 40) n.remove();
                }
            }
        });

        // Site-specific selectors (priority order)
        const selectors = isWechat
            ? ['#js_content', '.rich_media_content', 'article']
            : isDedao
                ? ['.article-body', '.iget-articles']
                : isWebflow
                    ? ['.u-rich-text-blog', '.w-richtext', 'article', 'main']
                    : [
                        '.available-content', '.post-content', 'article .body',
                        'article', '.entry-content', '.entry', '.entryPage',
                        '[data-permalink-context]', '#quarto-document-content',
                        'main', '[class*="body"]'
                    ];
        
        // a16z.com 正文在 .js-article-content。main 更长，会混入分享按钮、
        // 推荐文章和站点免责声明，必须像 Substack 一样锁定，不能按长度回退。
        const a16zArticle = document.querySelector('.js-article-content');
        let articleEl = isSubstack
            ? document.querySelector('.available-content')
            : (a16zArticle || null);
        let maxLen = 0;
        if (!articleEl) {
            for (const sel of selectors) {
                const el = document.querySelector(sel);
                if (el) {
                    const len = el.innerText.length;
                    if (len > maxLen) { maxLen = len; articleEl = el; }
                }
            }
        }
        
        if (!articleEl) {
            // Fallback container: still pin it so the Markdown conversion pass
            // reuses this exact node instead of returning an empty string.
            try { document.body.setAttribute('data-fetch-article-root', '1'); } catch (_) {}
            return { title: document.title, subtitle: '', author: '', date: '', content: document.body.innerText, html: document.body.innerHTML };
        }

        // === 标题提取（多策略，优先级递减） ===
        let title = '';
        if (isSubstack) {
            const visit = value => {
                if (!value || typeof value !== 'object') return [];
                if (Array.isArray(value)) return value.flatMap(visit);
                return [value, ...Object.values(value).flatMap(visit)];
            };
            // Substack exposes the real post title in window._preloads.post.title.
            // <title> and the NewsArticle JSON-LD headline may both be rewritten
            // with the author's "SEO title" (see lessons L049).
            let preloadTitle = '';
            try {
                const preloads = window._preloads || (typeof _preloads !== 'undefined' ? _preloads : null);
                if (preloads && preloads.post && typeof preloads.post.title === 'string') {
                    preloadTitle = preloads.post.title.trim();
                }
            } catch (_) {}
            if (preloadTitle) title = preloadTitle;
            if (!title) {
                const postH1 = document.querySelector('h1.post-title, h1[class*="post-title"]');
                if (postH1) title = postH1.innerText.trim();
            }
            if (!title) {
                const ogEl = document.querySelector('meta[property="og:title"]');
                if (ogEl) title = (ogEl.getAttribute('content') || '').trim();
            }
            for (const script of document.querySelectorAll('script[type="application/ld+json"]')) {
                if (title) break;
                try {
                    const item = visit(JSON.parse(script.textContent || '{}')).find(
                        candidate => candidate && candidate.headline && candidate.datePublished
                    );
                    if (item) {
                        title = String(item.headline).trim();
                        break;
                    }
                } catch (_) {}
            }
            if (!title) title = document.title.trim();
        }
        if (isWechat) {
            // WeChat: title is in #activity-name or h1.rich_media_title
            const wcTitleSelectors = ['#activity-name', 'h1.rich_media_title', 'h1'];
            for (const sel of wcTitleSelectors) {
                const el = document.querySelector(sel);
                if (el) {
                    const t = el.innerText.trim();
                    if (t && t.length > 1) { title = t; break; }
                }
            }
        }
        if (!title) {
            const titleSelectors = [
                '.entry h2', '.entryPage h2', '[data-permalink-context] h2',
                'h1.post-title', 'h1[class*="post-title"]', 'h1[class*="post"]',
                'article h1', '.pencraft h1',
                '[class*="title"] h1', '[class*="header"] h1',
                'h1'
            ];
            for (const sel of titleSelectors) {
                const els = document.querySelectorAll(sel);
                for (const el of els) {
                    const t = el.innerText.trim();
                    if (t && t.length > 3) { title = t; break; }
                }
                if (title) break;
            }
        }
        // 回退到 meta 标签；站点 masthead H1 不能压过 og:title / document.title
        const ogTitleEl = document.querySelector('meta[property="og:title"]');
        const ogTitle = ogTitleEl ? (ogTitleEl.getAttribute('content') || '').trim() : '';
        const siteH1 = ((document.querySelector('h1') || {}).innerText || '').trim();
        if (ogTitle && (!title || (title === siteH1 && ogTitle !== title))) {
            title = ogTitle;
        }
        if (!title) {
            title = ogTitle;
        }
        if (!title) {
            const metaTitle = document.querySelector('meta[name="title"]');
            if (metaTitle) title = metaTitle.getAttribute('content') || '';
        }
        if (!title) title = document.title;
        // 清理标题：去掉网站后缀（如 " - Cursor" " | Substack"）
        title = title.replace(/\\s*[-|–—]\\s*(Cursor|Substack|Medium|LinkedIn|Notion|Ghost|Andreessen Horowitz).*$/i, '').trim();

        const subtitleEl = document.querySelector('h3.subtitle, .subtitle, [class*="subtitle"]');
        let subtitle = subtitleEl ? subtitleEl.innerText.trim() : '';

        // === 作者提取（增强选择器） ===
        let author = '';
        if (isWechat) {
            // WeChat: author/account name is in #js_name or .rich_media_meta_nickname
            const wcAuthorSelectors = ['#js_name', 'a#js_name', '.rich_media_meta_nickname .rich_media_meta_text'];
            for (const sel of wcAuthorSelectors) {
                const el = document.querySelector(sel);
                if (el) {
                    const t = el.innerText.trim();
                    if (t && t.length > 0) { author = t; break; }
                }
            }
        }
        if (!author) {
            const authorSelectors = [
                '.author-name', '.byline a', '[data-testid="author-name"]',
                'a[class*="author"]', '.pencraft a[href*="@"]',
                'a[data-testid="post-ufi-author-link"]',
                '[rel="author"]', '.author', 'meta[name="author"]'
            ];
            for (const sel of authorSelectors) {
                const el = document.querySelector(sel);
                if (el) {
                    // meta 标签取 content 属性
                    const t = (el.tagName === 'META' ? el.getAttribute('content') : el.innerText || '').trim();
                    if (t && t.length > 1) { author = t; break; }
                }
            }
        }
        // 回退到 og:article:author
        if (!author) {
            const ogAuthor = document.querySelector('meta[property="article:author"], meta[property="og:article:author"]');
            if (ogAuthor) author = ogAuthor.getAttribute('content') || '';
        }

        // === 日期提取 ===
        let date = '';
        if (isWechat) {
            // WeChat: publish time is in #publish_time
            const wcDateEl = document.querySelector('#publish_time');
            if (wcDateEl) date = wcDateEl.innerText.trim();
        }
        if (!date && isSubstack) {
            const visit = value => {
                if (!value || typeof value !== 'object') return [];
                if (Array.isArray(value)) return value.flatMap(visit);
                return [value, ...Object.values(value).flatMap(visit)];
            };
            for (const script of document.querySelectorAll('script[type="application/ld+json"]')) {
                try {
                    const items = visit(JSON.parse(script.textContent || '{}'));
                    const exact = items.find(item =>
                        item && item.datePublished && item.headline &&
                        String(item.headline).trim() === title
                    );
                    const article = exact || items.find(item =>
                        item && item.datePublished &&
                        /article|posting/i.test(String(item['@type'] || ''))
                    );
                    if (article) {
                        date = article.datePublished;
                        break;
                    }
                } catch (_) {}
            }
        }
        if (!date) {
            const dateEl = document.querySelector(
                'time[datetime], time, .post-date, .mobile-date, [data-testid="post-date"], [class*="publish-date"]'
            );
            date = dateEl ? (dateEl.getAttribute('datetime') || dateEl.innerText.trim()) : '';
        }
        if (!date) {
            const publishedMeta = document.querySelector(
                'meta[property="article:published_time"], meta[name="article:published_time"], ' +
                'meta[itemprop="datePublished"]'
            );
            if (publishedMeta) date = publishedMeta.getAttribute('content') || '';
        }

        // 得到分享页/课程页：小节标题会占据 h1，真正标题、作者、发布时间在初始状态里。
        if (isDedao && window.__INITIAL_STATE__) {
            const info = window.__INITIAL_STATE__.packetInfo || {};
            if (info.article_title) title = String(info.article_title).trim();
            if (!subtitle && info.title) subtitle = String(info.title).trim();
            const lecturer = info.lecturer_list && info.lecturer_list[0];
            if (lecturer && lecturer.name) author = String(lecturer.name).trim();
            const pub = window.__INITIAL_STATE__.articleInfo
                && window.__INITIAL_STATE__.articleInfo.article
                && window.__INITIAL_STATE__.articleInfo.article.PublishTime;
            if (pub) {
                const d = new Date(pub * 1000);
                if (!Number.isNaN(d.getTime())) {
                    date = d.toISOString().slice(0, 10);
                }
            }
        }

        // Pin the exact container chosen during extraction. The Markdown
        // conversion pass below reuses this node; its selector list used to
        // differ from the extraction list (extraction has '[class*="body"]'),
        // which produced a 0-char Markdown on sites whose article root is only
        // matched by that fallback. See lessons-learned L072.
        try { articleEl.setAttribute('data-fetch-article-root', '1'); } catch (_) {}

        return { 
            title, subtitle, author, date, 
            content: articleEl.innerText, 
            html: articleEl.innerHTML 
        };
    }""", {
        "isWechat": is_wechat,
        "isDedao": is_dedao,
        "isWebflow": is_webflow,
        "isSubstack": is_substack,
    })

    title = article_data.get("title", "Untitled")
    print(f"📖 文章标题: {title}")
    print(f"📏 正文长度: {len(article_data.get('content', ''))} 字符")

    # Extract and download images
    print("🖼️  正在下载图片...")
    image_elements = await page.evaluate("""(args) => {
        const isWechat = args.isWechat;
        const isDedao = args.isDedao;
        const isSubstack = args.isSubstack;
        const a16zArticle = document.querySelector('.js-article-content');
        let articleEl = isSubstack
            ? document.querySelector('.available-content')
            : (a16zArticle || null);
        if (isWechat) {
            // WeChat: use #js_content directly
            articleEl = document.querySelector('#js_content') || document.querySelector('.rich_media_content');
        }
        if (!articleEl) {
            // X.com / Twitter 帖子内容选择器
            const xSelectors = ['[data-testid="tweetText"]', '.tweet-text', '[aria-label="Tweet text"]'];
            for (const sel of xSelectors) {
                const el = document.querySelector(sel);
                if (el && el.innerText.length > 0) {
                    articleEl = el;
                    break;
                }
            }
        }
        if (!articleEl) {
            const selectors = ['.article-body', '.iget-articles', '.available-content', '.post-content', 'article .body', 'article', '.entry-content', '.entry', '.entryPage', '[data-permalink-context]', '#quarto-document-content', 'main'];
            let maxLen = 0;
            for (const sel of selectors) {
                const el = document.querySelector(sel);
                if (el) {
                    const len = el.innerText.length;
                    if (len > maxLen) { maxLen = len; articleEl = el; }
                }
            }
        }
        if (!articleEl) articleEl = document.body;
        
        // X.com / Twitter: need to extract images from the whole page (not just article area)
        const isXcom = window.location.href.includes('x.com') || window.location.href.includes('twitter.com');
        
        let imgs;
        if (isXcom) {
            // For X.com, get images from the tweet container and the whole page (for embedded media)
            const tweetEl = document.querySelector('[data-testid="tweet"]') || document.querySelector('article');
            if (tweetEl) {
                imgs = tweetEl.querySelectorAll('img');
            }
            // Also get images from the main timeline area for embedded media
            if (!imgs || imgs.length === 0) {
                const timelineImgs = document.querySelectorAll('[data-testid="tweetPhoto"], [data-testid="cardEntity"] img, [data-testid="previewPhoto"] img');
                imgs = timelineImgs;
            }
        } else {
            imgs = articleEl.querySelectorAll('img');
        }
        
        function isArchiveNoise(node) {
            if (!isSubstack) return false;
            for (let current = node; current && current !== articleEl; current = current.parentElement) {
                const classes = String(current.className || '').toLowerCase();
                const testid = String(current.getAttribute?.('data-testid') || '').toLowerCase();
                if (/(subscribe|subscription|recommend|related|post-footer|disclaimer)/.test(classes + ' ' + testid)) {
                    return true;
                }
                const text = (current.innerText || '').trim().replace(/\\s+/g, ' ').toLowerCase();
                if (
                    text.startsWith('discover more from ') ||
                    text.startsWith('subscribe for more from ') ||
                    text.startsWith('this newsletter is provided for informational purposes only')
                ) return true;
            }
            return false;
        }

        return Array.from(imgs).map((img, i) => ({
            // For WeChat, prefer data-src (original high-res URL) over src (which may be a placeholder)
            src: (isWechat ? (img.getAttribute('data-src') || img.src) : (img.src || img.getAttribute('data-src'))) || '',  // isWechat from closure
            alt: img.alt || '',
            width: img.naturalWidth || img.width || 0,
            height: img.naturalHeight || img.height || 0,
            index: i,
            archiveNoise: isArchiveNoise(img)
        })).filter(x => {
            if (x.archiveNoise) return false;
            if (!x.src || x.src.startsWith('data:image/svg')) return false;
            if (x.src.includes('pixel') || x.src.includes('tracking')) return false;
            // For X.com, include larger images (not just avatars/profile pics)
            if (isXcom) {
                // Include images larger than 100x100 (filter out small avatars)
                if (x.width > 0 && x.width < 100 && x.height > 0 && x.height < 100) return false;
            } else {
                // Original filter for other sites
                if (x.width > 0 && x.width < 50 && x.height > 0 && x.height < 50) return false;
                // L040: Substack decorative dividers like 2920x10
                if (x.height > 0 && x.height < 100 && x.width / x.height > 15) return false;
                if (/_\\d+x1?0\\.png/.test(x.src) && /_2920x10|_3098x10/.test(x.src)) return false;
            }
            return true;
        });
    }""", {
        "isWechat": is_wechat,
        "isDedao": is_dedao,
        "isWebflow": is_webflow,
        "isSubstack": is_substack,
    })

    async def download_image(i, img_info):
        src = img_info["src"]
        if not src or src.startswith("data:"):
            return None

        ext = ".png"
        parsed_img = urllib.parse.urlparse(src)
        path_ext = Path(parsed_img.path).suffix.lower()
        if path_ext in (".jpg", ".jpeg", ".png", ".gif", ".webp"):
            ext = path_ext
        else:
            # WeChat images use ?wx_fmt=png/jpeg/gif format
            query_params = urllib.parse.parse_qs(parsed_img.query)
            wx_fmt = query_params.get("wx_fmt", query_params.get("tp", [None]))[0]
            if wx_fmt:
                wx_fmt = wx_fmt.lower()
                fmt_map = {"png": ".png", "jpeg": ".jpeg", "jpg": ".jpg", "gif": ".gif", "webp": ".webp"}
                ext = fmt_map.get(wx_fmt, ".png")

        url_hash = hashlib.md5(src.encode()).hexdigest()[:8]
        filename = f"img_{i+1:02d}_{url_hash}{ext}"
        local_path = images_dir / filename

        last_error = ""
        for attempt in range(3):
            try:
                response = await page.request.get(src)
                if response.ok:
                    content_bytes = await response.body()
                    if len(content_bytes) > 500:
                        local_path.write_bytes(content_bytes)
                        # Auto-convert WebP/SVG to PNG for compatibility
                        converted = _convert_image_format(local_path)
                        fmt_note = " (→PNG)" if converted else ""
                        print(f"  ✅ 图片 {i+1}/{len(image_elements)}: {filename} ({len(content_bytes)//1024}KB){fmt_note}")
                        return src, f"images/{filename}"
                    last_error = f"too small ({len(content_bytes)}B)"
                else:
                    last_error = f"HTTP {response.status}"
            except Exception as e:
                last_error = str(e)[:60]
            if attempt < 2:
                await page.wait_for_timeout(400 * (attempt + 1))
        print(f"  ⚠️  图片下载异常: {last_error}")
        return None

    download_results = await asyncio.gather(*(
        download_image(i, img_info)
        for i, img_info in enumerate(image_elements)
    ))
    image_map = {
        src: local_rel
        for result in download_results
        if result is not None
        for src, local_rel in [result]
    }
    if capture_mode == "agent_browser_html":
        # 快照模式没有浏览器登录态：图片下不动通常意味着需要 Cookie/登录，
        # 这种半成品不能当成功，交由调用方回退 CDP 模式重抓。
        failed_srcs = [
            img_info["src"]
            for img_info, result in zip(image_elements, download_results)
            if result is None and img_info.get("src") and not str(img_info.get("src")).startswith("data:")
        ]
        if failed_srcs:
            raise RuntimeError(
                f"SNAPSHOT_IMAGE_DOWNLOAD_FAILED: {len(failed_srcs)} 张图片无法在无登录态下下载"
                f"（可能是签名 URL / 防盗链 / 需登录），例如: {failed_srcs[:3]}。"
                "请回退 CDP 模式重抓。"
            )

    # Convert HTML to Markdown
    print("📝 正在转换为 Markdown...")
    markdown = await page.evaluate("""(args) => {
        const imageMap = args.imageMap;
        const extractedTitle = args.title;
        const isWechat = args.isWechat;
        const isDedao = args.isDedao;
        const isWebflow = args.isWebflow;
        const isSubstack = args.isSubstack;
        
        const a16zArticle = document.querySelector('.js-article-content');
        // Prefer the container pinned by the extraction pass so both stages
        // always convert the same DOM node (lessons-learned L072).
        let articleEl = document.querySelector('[data-fetch-article-root="1"]');
        if (!articleEl) articleEl = isSubstack
            ? document.querySelector('.available-content')
            : (a16zArticle || null);
        if (isWechat) {
            articleEl = document.querySelector('#js_content') || document.querySelector('.rich_media_content');
        }
        if (isWebflow && !articleEl) {
            articleEl = document.querySelector('.u-rich-text-blog') || document.querySelector('.w-richtext');
        }
        if (!articleEl) {
            const selectors = ['.article-body', '.iget-articles', '.available-content', '.post-content', 'article .body', 'article', '.entry-content', '.entry', '.entryPage', '[data-permalink-context]', '#quarto-document-content', 'main'];
            let maxLen = 0;
            for (const sel of selectors) {
                const el = document.querySelector(sel);
                if (el) {
                    const len = el.innerText.length;
                    if (len > maxLen) { maxLen = len; articleEl = el; }
                }
            }
        }
        if (!articleEl) return '';

        let skippedFirstH1 = false;

        function processNode(node, listDepth) {
            if (node.nodeType === Node.TEXT_NODE) {
                return node.textContent || '';
            }
            if (node.nodeType !== Node.ELEMENT_NODE) return '';

            const tag = node.tagName.toLowerCase();
            
            if (['button', 'form', 'nav', 'footer', 'script', 'style', 'noscript'].includes(tag)) return '';
            if (node.style && node.style.display === 'none') return '';
            
            if (node.className && typeof node.className === 'string' && (
                node.className.includes('subscription') || 
                node.className.includes('paywall') ||
                node.className.includes('footer') ||
                node.className.includes('mobile-date') ||
                node.className.includes('edit-page-link')
            )) return '';
            if (isSubstack) {
                const classes = String(node.className || '').toLowerCase();
                const testid = String(node.getAttribute?.('data-testid') || '').toLowerCase();
                const text = (node.innerText || '').trim().replace(/\\s+/g, ' ').toLowerCase();
                if (
                    /(subscribe|subscription|recommend|related|post-footer|disclaimer)/.test(classes + ' ' + testid) ||
                    text.startsWith('discover more from ') ||
                    text.startsWith('subscribe for more from ') ||
                    text.startsWith('this newsletter is provided for informational purposes only')
                ) return '';
            }

            const children = () => {
                let s = '';
                for (const c of node.childNodes) s += processNode(c, listDepth);
                return s;
            };

            switch (tag) {
                case 'h1': {
                    // 跳过正文中与已提取标题重复的第一个 h1
                    const h1Text = node.innerText.trim();
                    if (!skippedFirstH1 && extractedTitle && h1Text === extractedTitle) {
                        skippedFirstH1 = true;
                        return '';
                    }
                    return '\\n# ' + h1Text + '\\n\\n';
                }
                case 'h2': {
                    const h2Text = node.innerText.trim();
                    if (!skippedFirstH1 && extractedTitle && h2Text === extractedTitle) {
                        skippedFirstH1 = true;
                        return '';
                    }
                    return '\\n## ' + h2Text + '\\n\\n';
                }
                case 'h3': return '\\n### ' + node.innerText.trim() + '\\n\\n';
                case 'h4': return '\\n#### ' + node.innerText.trim() + '\\n\\n';
                case 'h5': return '\\n##### ' + node.innerText.trim() + '\\n\\n';
                case 'p': {
                    const t = children().trim();
                    return t ? t + '\\n\\n' : '';
                }
                case 'blockquote': {
                    const lines = children().trim().split('\\n').filter(l => l.trim());
                    return lines.map(l => '> ' + l.trim()).join('\\n') + '\\n\\n';
                }
                case 'ul': {
                    let s = '';
                    for (const li of node.querySelectorAll(':scope > li')) {
                        const indent = '  '.repeat(listDepth);
                        s += indent + '- ' + processNode(li, listDepth + 1).trim() + '\\n';
                    }
                    return s + '\\n';
                }
                case 'ol': {
                    let s = '', idx = 1;
                    for (const li of node.querySelectorAll(':scope > li')) {
                        const indent = '  '.repeat(listDepth);
                        s += indent + idx + '. ' + processNode(li, listDepth + 1).trim() + '\\n';
                        idx++;
                    }
                    return s + '\\n';
                }
                case 'strong': case 'b':
                    return '**' + (node.innerText || '') + '**';
                case 'em': case 'i':
                    return '*' + (node.innerText || '') + '*';
                case 'code':
                    return '`' + (node.innerText || '') + '`';
                case 'pre': {
                    const code = node.querySelector('code');
                    const text = code ? code.innerText : node.innerText;
                    return '\\n```\\n' + text + '\\n```\\n\\n';
                }
                case 'a': {
                    const href = node.getAttribute('href') || '';
                    const text = node.innerText.trim();
                    if (text && href && !href.startsWith('javascript:')) {
                        return '[' + text + '](' + href + ')';
                    }
                    return text || children();
                }
                case 'iframe': {
                    const src = node.getAttribute('src') || node.src || '';
                    if (!src) return '';
                    let href = src;
                    const yt = src.match(/(?:youtube(?:-nocookie)?\\.com\\/embed\\/|youtu\\.be\\/)([A-Za-z0-9_-]+)/);
                    if (yt) href = 'https://www.youtube.com/watch?v=' + yt[1];
                    const label = node.getAttribute('title') || (yt ? 'Watch on YouTube' : href);
                    return '\\n[' + label + '](' + href + ')\\n\\n';
                }
                case 'img': {
                    const src = node.src || node.getAttribute('data-src') || '';
                    if (src.startsWith('blob:')) return '';
                    const dataSrc = node.getAttribute('data-src') || '';
                    const alt = (node.alt || '').replace(/[\\[\\]]/g, '');
                    if (!src || src.includes('data:image/svg')) return '';
                    // Try matching imageMap with both src and data-src (WeChat uses data-src as key)
                    const localPath = imageMap[src] || imageMap[dataSrc];
                    if (!localPath) {
                        const w = node.naturalWidth || node.width || 0;
                        const h = node.naturalHeight || node.height || 0;
                        if ((w > 0 && w < 50 && h > 0 && h < 50) || /[,/]w_3[0-9],h_3[0-9]/.test(src)) {
                            return '';
                        }
                        if ((h > 0 && h < 100 && w / h > 15) || /_2920x10|_3098x10/.test(src)) {
                            return '';
                        }
                        return '\\n![' + alt + '](' + src + ')\\n\\n';
                    }
                    return '\\n![' + alt + '](' + localPath + ')\\n\\n';
                }
                case 'figure': {
                    const img = node.querySelector('img');
                    const caption = node.querySelector('figcaption');
                    if (img) {
                        const src = img.src || img.getAttribute('data-src') || '';
                        const alt = (img.alt || (caption ? caption.innerText.trim() : '')).replace(/[\\[\\]]/g, '');
                        if (!src || src.includes('data:image/svg')) return '';
                        const localPath = imageMap[src];
                        if (!localPath) {
                            const w = img.naturalWidth || img.width || 0;
                            const h = img.naturalHeight || img.height || 0;
                            if ((w > 0 && w < 50 && h > 0 && h < 50) || /[,/]w_3[0-9],h_3[0-9]/.test(src)) {
                                return caption ? ('*' + caption.innerText.trim() + '*\\n\\n') : '';
                            }
                            if ((h > 0 && h < 100 && w / h > 15) || /_2920x10|_3098x10/.test(src)) {
                                return caption ? ('*' + caption.innerText.trim() + '*\\n\\n') : '';
                            }
                            return '\\n![' + alt + '](' + src + ')\\n\\n';
                        }
                        let s = '\\n![' + alt + '](' + localPath + ')\\n';
                        if (caption) s += '*' + caption.innerText.trim() + '*\\n';
                        return s + '\\n';
                    }
                    return children();
                }
                case 'br': return '\\n';
                case 'hr': return '\\n---\\n\\n';
                case 'table': {
                    const rows = node.querySelectorAll('tr');
                    let s = '\\n';
                    rows.forEach((row, ri) => {
                        const cells = row.querySelectorAll('td, th');
                        const texts = Array.from(cells).map(c =>
                            processNode(c, listDepth).trim().replace(/\\n+/g, '<br>')
                        );
                        s += '| ' + texts.join(' | ') + ' |\\n';
                        if (ri === 0) s += '| ' + texts.map(() => '---').join(' | ') + ' |\\n';
                    });
                    return s + '\\n';
                }
                default:
                    return children();
            }
        }

        return processNode(articleEl, 0);
    }""", {
        "imageMap": image_map,
        "title": title,
        "isWechat": is_wechat,
        "isWebflow": is_webflow,
        "isSubstack": is_substack,
    })

    if is_substack:
        markdown = _strip_substack_archive_noise(
            markdown,
            article_data.get("author", ""),
        )

    markdown_text = re.sub(r"!\[[^\]]*\]\([^)]+\)", "", markdown or "").strip()
    extracted_len = len(article_data.get("content", "") or "")
    if extracted_len >= 500 and len(markdown_text) < 200:
        raise RuntimeError(
            f"Markdown 转换结果过短（{len(markdown_text)} 字符），"
            f"但提取正文有 {extracted_len} 字符。"
            "通常是正文容器选择器在提取/转换阶段不一致。"
        )

    referenced_images = re.findall(r"\((images/[^)\s]+)\)", markdown)
    remote_images = [
        url for url in re.findall(r"\((https?://[^)\s]+)\)", markdown)
        if re.search(r"\.(?:png|jpe?g|gif|webp)(?:\?|$)", url, re.I)
    ]
    if remote_images:
        # 排障用：把完整 Markdown 与每处命中的上下文落盘，避免只看到 URL 猜原因
        debug_md = output_path / "_debug_remote_image.md"
        debug_md.write_text(markdown or "", encoding="utf-8")
        contexts = []
        for url in dict.fromkeys(remote_images):
            for m in re.finditer(re.escape(url), markdown or ""):
                snippet = (markdown or "")[max(0, m.start() - 90):m.end() + 30]
                contexts.append(snippet.replace("\n", "\\n"))
                break
        raise RuntimeError(
            f"Markdown 仍含远程图片 URL: {list(dict.fromkeys(remote_images))[:8]}\n"
            f"命中上下文: {contexts[:4]}\n"
            f"完整 Markdown 已存: {debug_md}"
        )
    referenced_image_set = set(referenced_images)
    for local_rel in set(image_map.values()) - referenced_image_set:
        (output_path / local_rel).unlink(missing_ok=True)
    archived_images = list(dict.fromkeys(referenced_images))

    missing_images = [
        local_rel for local_rel in archived_images
        if not (output_path / local_rel).is_file()
    ]
    if missing_images:
        raise RuntimeError(f"正文引用的本地图片不存在: {missing_images}")

    substack_noise = (
        "discussion about this episode",
        "recent episodes",
        "subscribe for more from",
        "discover more from",
        "this newsletter is provided for informational purposes only",
        "read full story",
        "👋 hey there, i’m lenny",
        "👋 hey there, i'm lenny",
        "a full free year of",
        "finding this newsletter valuable",
        "would benefit from this newsletter",
        "give a gift subscription",
    )
    noise_hits = [
        marker for marker in substack_noise
        if is_substack and marker in markdown.lower()
    ]
    if noise_hits:
        raise RuntimeError(f"Substack 正文仍含平台噪音: {noise_hits}")

    # Build final document
    import datetime as _dt
    md_content = f"# {title}\n\n"
    if article_data.get("subtitle"):
        md_content += f"*{article_data['subtitle']}*\n\n"
    meta_parts = []
    if article_data.get("author"):
        meta_parts.append(f"作者: {article_data['author']}")
    if article_data.get("date"):
        meta_parts.append(f"日期: {article_data['date']}")
    if meta_parts:
        md_content += f"> {' | '.join(meta_parts)}\n\n"
    md_content += f"> 原文链接: {url}\n\n---\n\n"
    md_content += markdown
    md_content = re.sub(r"\n{4,}", "\n\n\n", md_content)

    md_path = output_path / "source.md"
    if md_path.exists() and md_path.read_text(encoding="utf-8") != md_content:
        raise FileExistsError(
            f"{md_path} 已存在且内容不同；请使用新的输出目录，避免覆盖不可变原文"
        )
    md_path.write_text(md_content, encoding="utf-8")
    source_sha256 = hashlib.sha256(md_content.encode("utf-8")).hexdigest()

    sample = re.sub(r"!\[[^\]]*\]\([^)]+\)", "", markdown)[:5000]
    cjk_count = len(re.findall(r"[\u3400-\u9fff]", sample))
    language = "zh" if sample and cjk_count / max(len(sample), 1) >= 0.3 else "non-zh"
    article_meta = {
        "title": title,
        "source_url": url,
        "source_title": title,
        "source_type": "article",
        "language": language,
        "subtitle": article_data.get("subtitle", ""),
        "author": article_data.get("author", ""),
        "date": article_data.get("date", ""),
        "content_length": len(article_data.get("content", "")),
        "image_count": len(archived_images),
        "images": archived_images,
        "fetched_at": _dt.datetime.now().isoformat(),
        "fetch_mode": capture_mode,
        "verification": {
            "ok": True,
            "source_sha256": source_sha256,
            "markdown_image_references": len(referenced_images),
            "unique_local_images": len(archived_images),
            "missing_local_images": 0,
            "platform_noise_hits": noise_hits,
            **({"snapshot_html_sha256": snapshot_sha256} if snapshot_sha256 else {}),
        },
    }
    meta_path = output_path / "meta.json"
    meta_path.write_text(json.dumps(article_meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"📋 元信息已保存: {meta_path}")

    print(f"\n✅ 标准工作包已生成: {output_path}")
    print(f"   不可变原文: {md_path}")
    print(f"   元信息: {meta_path}")
    print(f"   标题: {title}")
    print(f"   正文: {len(article_data.get('content', ''))} 字符")
    print(f"   图片: {len(archived_images)} 张")

    return str(md_path)


# ══════════════════════════════════════════════════════════════════════
# Agent-browser HTML snapshot mode (--from-html, 2026-12-16)
# ══════════════════════════════════════════════════════════════════════
# 默认首选路径：agent 先用「自己内置的浏览器操作」打开原文（真实渲染、
# 可滚动/等懒加载/处理 cookie 弹窗/人工登录），把渲染后的完整 HTML
# （document.documentElement.outerHTML，或带 <body> 的片段）存盘，再交给
# 本脚本的 --from-html 走同一套提取 / 图片下载 / Markdown 转换 / 校验。
# 内置浏览器不可用或快照模式失败时，才回退到 playwright + CDP（fetch 默认行为）。

_SNAPSHOT_STAGING_DIRNAME = ".agent_snapshot_tmp"


async def _snapshot_paywall_reason(page) -> str:
    """Generic paywall / login-wall check on the agent-captured HTML snapshot."""
    try:
        info = await page.evaluate(
            """() => {
                const body = document.body ? (document.body.innerText || '') : '';
                const payEl = document.querySelector(
                    '[data-testid="paywall"], .paywall, [class*="paywall"]'
                );
                const markers = [
                    'This post is for paid subscribers',
                    'This post is for paying subscribers',
                    'Subscribe to read',
                    'Upgrade to paid',
                    'Create an account to read',
                ];
                const hit = markers.find(m => body.includes(m)) || '';
                const contentEl = document.querySelector(
                    '.available-content, article, .post-content, .body, #js_content'
                );
                const contentLength = contentEl ? contentEl.innerText.length : 0;
                return { hasPaywall: !!payEl || !!hit, marker: hit, contentLength };
            }"""
        )
    except Exception:
        return ""
    if info and info.get("hasPaywall") and info.get("contentLength", 0) < 2000:
        return (
            "页面疑似付费墙/登录墙（"
            f"{info.get('marker') or '命中 paywall 元素'}，可见正文 {info.get('contentLength', 0)} 字符）"
        )
    return ""


async def _fetch_from_html_snapshot(
    url: str,
    snapshot_path: str,
    output_dir: str,
    debug_screenshot: bool = False,
):
    """Build the standard work package from an agent-captured HTML snapshot.

    The snapshot is served back at the real URL through Playwright request
    routing (no network navigation, no CDP, no login state), so relative URLs
    and window.location behave like the live page while the DOM stays frozen at
    exactly what the agent captured. Scripts/XHR are blocked; images/styles are
    still fetched from the network so naturalWidth keeps working.

    Everything is written into a staging dir and only moved into output_dir
    after extraction + verification succeed, so the caller can safely fall back
    to CDP mode with a clean output directory.
    """
    from playwright.async_api import async_playwright

    if _is_wechat_article(url):
        raise RuntimeError(
            "WECHAT_MCP_ONLY: 微信公众号文章必须走乐享 MCP file_create_hyperlink，禁止抓取。"
        )

    snapshot_file = Path(snapshot_path).expanduser().resolve()
    if not snapshot_file.is_file():
        raise RuntimeError(f"SNAPSHOT_MISSING: 找不到 HTML 快照文件 {snapshot_file}")
    html = snapshot_file.read_text(encoding="utf-8", errors="replace").strip()
    if not html:
        raise RuntimeError("SNAPSHOT_EMPTY: HTML 快照为空")
    if not re.search(r"<html[\s>]", html, re.IGNORECASE):
        html = (
            '<!DOCTYPE html><html><head><meta charset="utf-8"></head>'
            f"<body>{html}</body></html>"
        )
    elif not html.lower().startswith("<!doctype"):
        html = "<!DOCTYPE html>\n" + html
    snapshot_sha = hashlib.sha256(html.encode("utf-8")).hexdigest()

    output_path = Path(output_dir).resolve()
    output_path.mkdir(parents=True, exist_ok=True)
    staging = output_path / _SNAPSHOT_STAGING_DIRNAME
    if staging.exists():
        shutil.rmtree(staging, ignore_errors=True)
    staging.mkdir(parents=True)
    images_dir = staging / "images"
    images_dir.mkdir()

    is_substack = _is_substack_site(url)
    is_dedao = _is_dedao_article(url)
    is_webflow = _is_webflow_blog(url)

    try:
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            try:
                context = await browser.new_context(
                    viewport={"width": 1280, "height": 900},
                    user_agent=(
                        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                        "AppleWebKit/537.36 (KHTML, like Gecko) "
                        "Chrome/131.0.0.0 Safari/537.36"
                    ),
                )
                page = await context.new_page()

                async def _serve_snapshot(route):
                    request = route.request
                    if request.is_navigation_request() and request.resource_type == "document":
                        await route.fulfill(
                            status=200,
                            content_type="text/html; charset=utf-8",
                            body=html,
                        )
                    elif request.resource_type in (
                        "script", "xhr", "fetch", "websocket", "eventsource", "manifest"
                    ):
                        # 保持快照 DOM 不被页面脚本改写（反爬脚本也不会再触发）
                        await route.abort()
                    else:
                        await route.continue_()

                await page.route("**/*", _serve_snapshot)
                print("📥 载入 agent 内置浏览器 HTML 快照（不连接 CDP，不执行页面脚本）")
                try:
                    await page.goto(url, wait_until="load", timeout=45000)
                except Exception as e:
                    print(f"⚠️  快照页资源加载超时，继续: {str(e)[:120]}")
                await page.wait_for_timeout(800)

                if not is_substack and await _detect_substack_page(page):
                    is_substack = True
                    print("📰 快照页面为 Substack 自定义域，锁定 .available-content")

                paywall_reason = await _snapshot_paywall_reason(page)
                if not paywall_reason:
                    paywall_reason = await _paywall_login_block_reason(page)
                if paywall_reason:
                    raise RuntimeError(
                        "PAYWALL_LOGIN_REQUIRED: "
                        f"{paywall_reason}。已停止，未写入 source.md。"
                        "请按付费墙规则改用 CDP 模式在 CDP Chrome 中登录，"
                        "登录完成并由用户确认后再抓取一次，不要自动重试。"
                    )

                await _extract_and_save(
                    page,
                    url,
                    staging,
                    images_dir,
                    is_wechat=False,
                    is_dedao=is_dedao,
                    is_webflow=is_webflow,
                    is_substack=is_substack,
                    debug_screenshot=debug_screenshot,
                    capture_mode="agent_browser_html",
                    snapshot_sha256=snapshot_sha,
                )
            finally:
                await browser.close()

        # 全部校验通过后才移入正式工作目录；失败时正式目录保持干净，方便回退 CDP
        staged_md = staging / "source.md"
        final_md = output_path / "source.md"
        if final_md.exists() and final_md.read_text(encoding="utf-8") != staged_md.read_text(encoding="utf-8"):
            raise FileExistsError(
                f"{final_md} 已存在且内容不同；请使用新的输出目录，避免覆盖不可变原文"
            )
        for item in list(staging.iterdir()):
            target = output_path / item.name
            if target.exists():
                if target.is_dir():
                    shutil.rmtree(target)
                else:
                    target.unlink()
            shutil.move(str(item), str(target))
        shutil.rmtree(staging, ignore_errors=True)
        print("✅ agent 快照模式完成：提取、图片与校验均通过")
        return str(final_md)
    except Exception:
        shutil.rmtree(staging, ignore_errors=True)
        raise


async def fetch_article(
    url: str,
    output_dir: str,
    headless: bool = True,
    use_cdp: bool = True,
    debug_screenshot: bool = False,
    from_html: str | None = None,
):
    """Fetch article content and images.

    Three modes:
    - Agent HTML snapshot mode (from_html=<file>): 默认首选（2026-12-16 起）。
      Agent 先用自己内置的浏览器工具打开页面并把渲染后的 HTML 存盘，本脚本
      只负责离线提取/下载图片/校验，不连接 CDP、不启动带登录态的 Chrome。
    - CDP mode (use_cdp=True): Connects to real Chrome via CDP port 9222,
      bypassing Cloudflare and Google anti-automation detection.
      Best for OpenAI, LinkedIn, Google-auth sites、付费墙/登录态来源。
    - Cookie injection mode (use_cdp=False): Reads Chrome cookies and injects into Playwright.

    Cloudflare-protected sites (openai.com, etc.) are automatically detected
    and will auto-upgrade to CDP mode with a warning.
    """
    if from_html:
        return await _fetch_from_html_snapshot(
            url, from_html, output_dir, debug_screenshot=debug_screenshot
        )

    from playwright.async_api import async_playwright

    output_path = Path(output_dir).resolve()
    output_path.mkdir(parents=True, exist_ok=True)
    images_dir = output_path / "images"
    images_dir.mkdir(exist_ok=True)

    # Parse the URL domain
    parsed = urllib.parse.urlparse(url)
    domain = parsed.hostname
    base_domain = ".".join(domain.split(".")[-2:])
    is_substack = _is_substack_site(url)
    is_wechat = _is_wechat_article(url)
    is_dedao = _is_dedao_article(url)
    is_webflow = _is_webflow_blog(url)

    # Auto-upgrade to CDP mode for Cloudflare-protected sites
    if not use_cdp and _is_cloudflare_likely(url):
        print(f"🛡️  {domain} 使用 Cloudflare 保护，自动切换到 CDP 模式")
        use_cdp = True

    # Auto-upgrade to CDP mode for Substack sites (avoid automation detection)
    if not use_cdp and is_substack:
        print(f"📰 检测到 Substack 站点，自动切换到 CDP 模式（避免自动化检测）")
        use_cdp = True

    pw_manager = None

    # ══════════════════════════════════════════════════════════════════
    # CDP mode: connect to real Chrome browser
    # ══════════════════════════════════════════════════════════════════
    if use_cdp:
        print("🔗 使用 CDP 模式连接真实 Chrome...")
        async with async_playwright() as p:
            browser, context, page = await _create_cdp_context(p, strict_cdp=True)

            print(f"📥 在已连接的 CDP Chrome 新标签页中加载: {url}")
            try:
                wait_until = "domcontentloaded" if is_substack else "networkidle"
                await page.goto(url, wait_until=wait_until, timeout=60000)
            except Exception as e:
                print(f"⚠️  页面加载超时，继续: {e}")
                await page.wait_for_timeout(5000)

            # Wait for Cloudflare challenge if detected
            await _wait_for_cloudflare(page)

            if not is_substack and await _detect_substack_page(page):
                is_substack = True
                print("📰 页面检测为 Substack 自定义域，锁定 .available-content")

            if is_substack:
                await page.wait_for_function(
                    """() => {
                        const el = document.querySelector('.available-content');
                        return el && el.innerText.trim().length >= 100;
                    }""",
                    timeout=15000,
                )
            else:
                await page.wait_for_timeout(3000)

            # === Substack login check in CDP mode ===
            if is_substack:
                print("🔍 Substack 登录态校验...")
                login_status = await _check_substack_login(page)
                print(f"   {login_status['detail']}")

                login_required = (
                    not login_status["logged_in"]
                    and (
                        login_status["has_paywall"]
                        or login_status["content_length"] < 2000
                    )
                )
                if login_required:
                    print("\n" + "=" * 60)
                    print("🔐 Substack 未登录！请在 Chrome 浏览器中完成以下操作：")
                    print(f"   1. 在 Chrome 中打开: {url}")
                    print("   2. 点击右上角 'Sign in' 登录你的 Substack 账号")
                    print("   3. 确认登录成功（右上角显示头像）")
                    print("   4. 回到终端输入 'y' 继续")
                    print("=" * 60)

                    max_attempts = 5
                    for attempt in range(max_attempts):
                        try:
                            user_input = await asyncio.get_event_loop().run_in_executor(
                                None, lambda: input("\n⏳ 登录完成后输入 'y' 继续（'q' 取消）: ")
                            )
                        except (EOFError, KeyboardInterrupt):
                            print("\n⚠️  stdin 不可用，等待 30 秒后自动检测...")
                            await page.wait_for_timeout(30000)
                            user_input = "y"

                        if user_input.strip().lower() == "q":
                            print("⚠️  跳过登录，将抓取当前可见内容")
                            break

                        if user_input.strip().lower() == "y":
                            print("🔄 重新加载页面并验证...")
                            try:
                                await page.goto(url, wait_until="networkidle", timeout=60000)
                            except Exception:
                                await page.wait_for_timeout(5000)
                            await page.wait_for_timeout(3000)

                            login_status = await _check_substack_login(page)
                            print(f"   {login_status['detail']}")
                            if login_status["logged_in"]:
                                print("✅ 登录验证通过！")
                                break
                            else:
                                remaining = max_attempts - attempt - 1
                                if remaining > 0:
                                    print(f"⚠️  验证未通过（还有 {remaining} 次机会）")
                                else:
                                    print("⚠️  多次验证未通过，将抓取当前可见内容")
                elif login_status["logged_in"]:
                    # Logged in — check if paywall still blocks full content
                    if login_status["has_paywall"]:
                        print("⚠️  已登录但仍检测到付费墙（可能需要付费订阅此频道）")
                else:
                    print("✅ 公开文章内容完整，无需登录")

            # Scroll to load lazy content
            await _scroll_page(page, is_wechat=is_wechat, is_dedao=is_dedao)

            paywall_reason = await _paywall_login_block_reason(page)
            if paywall_reason:
                await page.close()
                raise RuntimeError(
                    "PAYWALL_LOGIN_REQUIRED: "
                    f"{paywall_reason}。已停止，未写入 source.md。"
                    "请在当前 CDP Chrome 窗口登录；登录完成并由用户确认后，再执行一次抓取。"
                    "不要自动重试，不要注入 Cookie，不要改抓其他 URL。"
                )

            # Extract content
            result = await _extract_and_save(
                page,
                url,
                output_path,
                images_dir,
                is_wechat=is_wechat,
                is_dedao=is_dedao,
                is_webflow=is_webflow,
                is_substack=is_substack,
                debug_screenshot=debug_screenshot,
                capture_mode="cdp",
            )

            # Close the tab we opened (don't close the browser — it's the user's Chrome)
            await page.close()
            return result

    # ══════════════════════════════════════════════════════════════════
    # Cookie injection mode (original behavior)
    # ══════════════════════════════════════════════════════════════════

    # Extract cookies from Chrome for relevant domains
    all_cookies = []
    has_substack_storage = is_substack and SUBSTACK_STORAGE_PATH.exists()
    
    if has_substack_storage:
        print(f"💾 检测到 Substack 登录态缓存: {SUBSTACK_STORAGE_PATH}")
    else:
        cookie_domains = [base_domain]
        if is_substack:
            cookie_domains.append("substack.com")
        for d in cookie_domains:
            cookies = get_chrome_cookies_for_domain(d)
            all_cookies.extend(cookies)

    no_cookies = not all_cookies and not has_substack_storage
    if no_cookies and not is_substack and not is_wechat:
        print("⚠️  未找到 Chrome cookies，将打开浏览器窗口供手动登录")
        headless = False

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=headless)
        
        context_kwargs = {
            "viewport": {"width": 1280, "height": 900},
            "user_agent": (
                "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/131.0.0.0 Safari/537.36"
            ),
        }
        if has_substack_storage:
            context_kwargs["storage_state"] = str(SUBSTACK_STORAGE_PATH)
        
        context = await browser.new_context(**context_kwargs)

        if all_cookies and not has_substack_storage:
            print(f"🍪 注入 {len(all_cookies)} 个 cookies...")
            for cookie in all_cookies:
                try:
                    cookie_data = {
                        "name": cookie["name"],
                        "value": cookie["value"],
                        "path": cookie.get("path", "/"),
                        "secure": cookie.get("secure", False),
                        "httpOnly": cookie.get("httpOnly", False),
                        "sameSite": cookie.get("sameSite", "None"),
                    }
                    cookie_domain = cookie.get("domain", "")
                    if cookie_domain.startswith("."):
                        cookie_data["domain"] = cookie_domain
                    else:
                        cookie_data["url"] = f"https://{cookie_domain}"
                    if cookie.get("expires", -1) > 0:
                        cookie_data["expires"] = cookie["expires"]
                    await context.add_cookies([cookie_data])
                except Exception:
                    pass

        page = await context.new_page()

        print("📥 正在加载页面...")
        try:
            await page.goto(url, wait_until="networkidle", timeout=60000)
        except Exception as e:
            print(f"⚠️  页面加载超时，继续尝试: {e}")
            await page.wait_for_timeout(5000)

        # Wait for Cloudflare challenge if detected
        await _wait_for_cloudflare(page)

        if not is_substack and await _detect_substack_page(page):
            is_substack = True
            print("📰 页面检测为 Substack 自定义域，锁定 .available-content")

        # === WeChat article: no login needed, just wait for content ===
        if is_wechat:
            print("🔍 检测到微信公众号文章，无需登录，等待内容加载...")
            await page.wait_for_timeout(3000)
        # === Substack-specific login detection ===
        elif is_substack:
            print("🔍 检测到 Substack 站点，正在检查登录状态...")
            await page.wait_for_timeout(2000)
            login_status = await _check_substack_login(page)
            print(f"   {login_status['detail']}")
            
            if not login_status["logged_in"]:
                if has_substack_storage:
                    print("⚠️  缓存的登录态已过期，需要重新登录")
                    SUBSTACK_STORAGE_PATH.unlink(missing_ok=True)
                browser_new, context, page, pw_manager = await _guide_substack_login(
                    page, browser, context, url
                )
                browser = browser_new
            else:
                if has_substack_storage:
                    await context.storage_state(path=str(SUBSTACK_STORAGE_PATH))
                    print("💾 登录态缓存已刷新")
        
        # === Generic (non-Substack, non-WeChat) login fallback ===
        elif no_cookies and not is_wechat:
            print("\n" + "=" * 60)
            print("🔐 请在浏览器中完成以下操作：")
            print("   1. 登录你的账号（确保有该文章的阅读权限）")
            print("   2. 确认页面已显示完整文章内容（无付费墙）")
            print("   3. 回到终端，按回车键继续抓取")
            print("=" * 60)
            
            try:
                await asyncio.get_event_loop().run_in_executor(
                    None, lambda: input("\n⏳ 登录完成后按 回车键 继续...")
                )
            except (EOFError, KeyboardInterrupt):
                print("\n⚠️  stdin 不可用，等待 15 秒后继续...")
                await page.wait_for_timeout(15000)
            
            print("\n🔄 收到确认信号，正在重新加载页面...")
            try:
                await page.goto(url, wait_until="networkidle", timeout=60000)
            except Exception as e:
                print(f"⚠️  页面重新加载超时，继续尝试: {e}")
                await page.wait_for_timeout(5000)
            
            await page.wait_for_timeout(3000)
            
            paywall_status = await page.evaluate("""() => {
                const paywallEl = document.querySelector('[data-testid="paywall"], .paywall');
                const body = document.body.innerText;
                const hasPaywall = !!paywallEl ||
                                  body.includes('This post is for paid subscribers') ||
                                  body.includes('Subscribe to read');
                const contentEl = document.querySelector('article') || document.querySelector('.available-content');
                const contentLength = contentEl ? contentEl.innerText.length : 0;
                return { hasPaywall, contentLength };
            }""")
            
            if paywall_status["hasPaywall"]:
                print(f"⚠️  仍检测到付费墙（内容 {paywall_status['contentLength']} 字符），不会把预览当全文")
            else:
                print(f"✅ 未检测到付费墙，内容 {paywall_status['contentLength']} 字符，继续抓取...")

        await page.wait_for_timeout(3000)

        # Scroll to load lazy content
        await _scroll_page(page, is_wechat=is_wechat, is_dedao=is_dedao)

        # Check if paywall is still blocking
        paywall_check = await page.evaluate("""() => {
            const body = document.body.innerText;
            const paywallEl = document.querySelector('[data-testid="paywall"], .paywall');
            const hasPaywall = !!paywallEl ||
                              body.includes('Subscribe to read') || 
                              body.includes('This post is for paying subscribers') ||
                              body.includes('This post is for paid subscribers') ||
                              body.includes('Upgrade to paid');
            const contentLength = document.querySelector('.available-content, article, .post-content, .body')?.innerText?.length || 0;
            return { hasPaywall, contentLength };
        }""")

        print(f"📊 内容长度: {paywall_check['contentLength']} 字符, 付费墙: {paywall_check['hasPaywall']}")

        if paywall_check["hasPaywall"] and paywall_check["contentLength"] < 2000:
            await page.close()
            raise RuntimeError(
                "PAYWALL_LOGIN_REQUIRED: 仍被付费墙拦截。"
                "已停止，未写入 source.md。请在当前浏览器窗口登录，"
                "用户确认后再抓取一次。不要自动重试。"
            )
        dedao_block = await _paywall_login_block_reason(page)
        if dedao_block:
            await page.close()
            raise RuntimeError(
                "PAYWALL_LOGIN_REQUIRED: "
                f"{dedao_block}。已停止，未写入 source.md。"
                "请在当前浏览器窗口登录，用户确认后再抓取一次。不要自动重试。"
            )

        # Extract content and save
        result = await _extract_and_save(
            page,
            url,
            output_path,
            images_dir,
            is_wechat=is_wechat,
            is_dedao=is_dedao,
            is_webflow=is_webflow,
            is_substack=is_substack,
            debug_screenshot=debug_screenshot,
            capture_mode="playwright",
        )

        await browser.close()
        if pw_manager:
            await pw_manager.stop()
        return result


async def substack_login():
    """Standalone Substack login using the persistent CDP Chrome profile."""
    from playwright.async_api import async_playwright

    print("🔐 Substack 登录")
    print("=" * 60)
    print("将复用 9222 端口的 CDP Chrome，不会启动 Google Chrome for Testing。")
    print("\n请在 CDP Chrome 中完成 Substack 登录：")
    print("  1. 点击 'Sign in' 登录您的账号")
    print("  2. 登录成功后页面右上角应显示您的头像")
    print("  3. 回到终端输入 'y' 确认")
    print("=" * 60)

    async with async_playwright() as p:
        browser, context, page = await _create_cdp_context(p, strict_cdp=True)
        await page.goto("https://substack.com/sign-in", wait_until="networkidle", timeout=60000)

        for attempt in range(5):
            try:
                user_input = await asyncio.get_event_loop().run_in_executor(
                    None, lambda: input("\n⏳ 登录完成后请输入 'y' 确认: ")
                )
            except (EOFError, KeyboardInterrupt):
                break
            
            if user_input.strip().lower() == "y":
                try:
                    await page.goto("https://substack.com", wait_until="networkidle", timeout=30000)
                except Exception:
                    await page.wait_for_timeout(5000)
                await page.wait_for_timeout(2000)

                login_status = await _check_substack_login(page)
                print(f"   {login_status['detail']}")

                if login_status["logged_in"]:
                    print("✅ 登录态已保存在 CDP Chrome profile，后续抓取会直接复用。")
                    await page.close()
                    return
                remaining = 4 - attempt
                if remaining > 0:
                    print(f"⚠️  验证未通过，请确认已登录（还有 {remaining} 次机会）")
            elif user_input.strip().lower() == "q":
                break

        await page.close()
        print("❌ 登录未完成")


def main():
    parser = argparse.ArgumentParser(description="使用 Chrome cookies 抓取付费文章")
    subparsers = parser.add_subparsers(dest="command")
    
    # Default: fetch article (also works without subcommand for backward compat)
    fetch_parser = subparsers.add_parser("fetch", help="抓取文章内容")
    fetch_parser.add_argument("url", help="文章 URL")
    fetch_parser.add_argument("--output-dir", "-o", required=True, help="输出目录")
    fetch_parser.add_argument("--headless", action="store_true", default=True, help="无头模式（默认）")
    fetch_parser.add_argument("--no-headless", action="store_true", help="显示浏览器窗口")
    fetch_parser.set_defaults(use_cdp=True)
    fetch_parser.add_argument("--cdp", dest="use_cdp", action="store_true", help="使用 CDP 模式连接并复用真实 Chrome（默认）")
    fetch_parser.add_argument("--no-cdp", dest="use_cdp", action="store_false", help="显式使用隔离的 Playwright 浏览器（无既有登录态）")
    fetch_parser.add_argument("--debug-screenshot", action="store_true", help="保存调试截图（默认关闭）")
    fetch_parser.add_argument(
        "--from-html",
        default=None,
        metavar="FILE",
        help=(
            "首选路径：接受 agent 内置浏览器保存的渲染后 HTML 快照"
            "（document.documentElement.outerHTML，或 <body> 片段）；"
            "不连接 CDP、不访问网络导航。失败时退出码 2（可回退 CDP），"
            "命中付费墙退出码 3（停等登录）"
        ),
    )
    
    # Login subcommand
    subparsers.add_parser("login", help="登录 Substack 并缓存登录态到 ~/.substack/storage_state.json")
    
    args, remaining = parser.parse_known_args()
    
    if args.command == "login":
        asyncio.run(substack_login())
    elif args.command == "fetch":
        headless = not args.no_headless
        if args.from_html:
            try:
                result = asyncio.run(fetch_article(
                    url=args.url,
                    output_dir=args.output_dir,
                    headless=headless,
                    use_cdp=args.use_cdp,
                    debug_screenshot=args.debug_screenshot,
                    from_html=args.from_html,
                ))
            except Exception as exc:
                message = f"{type(exc).__name__}: {exc}"
                print(f"\n⚠️  agent 浏览器快照模式失败: {message}")
                if "PAYWALL_LOGIN_REQUIRED" in message:
                    print("PAYWALL_LOGIN_REQUIRED: 付费墙/登录墙。按付费墙规则改用 CDP 模式停等登录，不要自动重试。")
                    sys.exit(3)
                if "WECHAT_MCP_ONLY" in message:
                    print("微信公众号文章不走网页抓取：改用乐享 MCP file_create_hyperlink 原生导入。")
                    sys.exit(4)
                if "FileExistsError" in message:
                    print("NEED_NEW_WORK_DIR: 目标目录已有内容不同的 source.md；请换新的输出目录后再抓取，不要回退 CDP 覆盖。")
                    sys.exit(5)
                print("FALLBACK_TO_CDP=1: 请改用 `fetch_article.py fetch <URL> --output-dir <DIR>`（playwright + CDP）重试。")
                sys.exit(2)
            if result:
                print(f"\n🎉 完成!")
            else:
                print("\n❌ 抓取失败（快照模式）")
                print("FALLBACK_TO_CDP=1: 请改用 playwright + CDP 模式重试。")
                sys.exit(2)
        else:
            result = asyncio.run(fetch_article(
                url=args.url,
                output_dir=args.output_dir,
                headless=headless,
                use_cdp=args.use_cdp,
                debug_screenshot=args.debug_screenshot,
            ))
            if result:
                print(f"\n🎉 完成!")
            else:
                print("\n❌ 抓取失败")
                sys.exit(1)
    else:
        # Backward compatibility: treat positional args as URL + --output-dir
        # Re-parse with the old interface
        compat_parser = argparse.ArgumentParser()
        compat_parser.add_argument("url", help="文章 URL")
        compat_parser.add_argument("--output-dir", "-o", required=True, help="输出目录")
        compat_parser.add_argument("--headless", action="store_true", default=True)
        compat_parser.add_argument("--no-headless", action="store_true")
        compat_parser.add_argument("--debug-screenshot", action="store_true")
        compat_args = compat_parser.parse_args()
        headless = not compat_args.no_headless
        result = asyncio.run(fetch_article(
            url=compat_args.url,
            output_dir=compat_args.output_dir,
            headless=headless,
            debug_screenshot=compat_args.debug_screenshot,
        ))
        if result:
            print(f"\n🎉 完成!")
        else:
            print("\n❌ 抓取失败")
            sys.exit(1)


if __name__ == "__main__":
    main()
