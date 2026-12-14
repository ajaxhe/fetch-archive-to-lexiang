> 作者: Frederik Kratzert

> 发布日期: 2016-02-12

> 原文链接: https://kratzert.github.io/2016/02/12/understanding-the-gradient-flow-through-the-batch-normalization-layer.html

---

# Naive implemantation of the backward pass through the BatchNorm-Layer / BatchNorm 层反向传播的朴素实现

At the moment there is a wonderful course running at Standford University, called [CS231n - Convolutional Neural Networks for Visual Recognition](http://cs231n.stanford.edu/), held by Andrej Karpathy, Justin Johnson and Fei-Fei Li. Fortunately all the [course material](http://cs231n.stanford.edu/syllabus.html) is provided for free and all the lectures are recorded and uploaded on [Youtube](https://www.youtube.com/playlist?list=PLkt2uSq6rBVctENoVBg1TpCC7OQi31AlC). This class gives a wonderful intro to machine learning/deep learning coming along with programming assignments.

目前斯坦福大学有一门非常精彩的课程正在开设，名为 [CS231n - 面向视觉识别的卷积神经网络](http://cs231n.stanford.edu/)，由 Andrej Karpathy、Justin Johnson 和 Fei-Fei Li 主讲。幸运的是，所有[课程资料](http://cs231n.stanford.edu/syllabus.html)均免费提供，所有讲座也已录制并上传至 [YouTube](https://www.youtube.com/playlist?list=PLkt2uSq6rBVctENoVBg1TpCC7OQi31AlC)。这门课程为机器学习与深度学习提供了极佳的入门指导，并配有编程作业。

## Batch Normalization / 批量归一化

One Topic, which kept me quite busy for some time was the implementation of [Batch Normalization](http://arxiv.org/abs/1502.03167), especially the backward pass. Batch Normalization is a technique to provide any layer in a Neural Network with inputs that are zero mean/unit variance - and this is basically what they like! But BatchNorm consists of one more step which makes this algorithm really powerful. Let’s take a look at the BatchNorm Algorithm:

有一个主题曾让我花费了不少时间去钻研，那就是 [Batch Normalization](http://arxiv.org/abs/1502.03167)（批量归一化）的实现，尤其是其反向传播过程。Batch Normalization 是一种为神经网络中的任意层提供零均值、单位方差输入的技术——这基本上正是各网络层所喜欢的输入分布！但 BatchNorm 还包含额外的一步，正是这一步让该算法变得真正强大。让我们来看一下 BatchNorm 算法：

![](images/img_01_cfc16c2e.png)

Algorithm of Batch Normalization copied from the Paper by Ioffe and Szegedy mentioned above.

截取自上文提及的 Ioffe 与 Szegedy 论文中的 Batch Normalization 算法。

Look at the last line of the algorithm. After normalizing the input `x` the result is squashed through a linear function with parameters `gamma` and `beta`. These are learnable parameters of the BatchNorm Layer and make it basically possible to say “Hey!! I don’t want zero mean/unit variance input, give me back the raw input - it’s better for me.” If `gamma = sqrt(var(x))` and `beta = mean(x)`, the original activation is restored. This is, what makes BatchNorm really powerful. We initialize the BatchNorm Parameters to transform the input to zero mean/unit variance distributions but during training they can learn that any other distribution might be better.
Anyway, I don’t want to spend to much time on explaining Batch Normalization. If you want to learn more about it, the [paper](http://arxiv.org/abs/1502.03167) is very well written and [here](https://youtu.be/gYpoJMlgyXA?list=PLkt2uSq6rBVctENoVBg1TpCC7OQi31AlC&t=3078) Andrej is explaining BatchNorm in class.

请看算法的最后一行。在对输入 `x` 进行归一化之后，结果会通过一个带有参数 `gamma` 和 `beta` 的线性函数进行缩放和平移。这两个参数是 BatchNorm 层的可学习参数，它们本质上使网络层能够表达：“嘿！我不想要零均值/单位方差的输入，把原始输入还给我——原始输入对我更有效。”如果 `gamma = sqrt(var(x))` 且 `beta = mean(x)`，原始激活值就会被完整还原。这正是 BatchNorm 真正强大的原因。我们初始化 BatchNorm 参数，将输入转换为零均值、单位方差的分布，但在训练过程中，它们可以自行学习到其他更优的分布。无论如何，我不想花太多篇幅解释 Batch Normalization 本身。如果你想深入了解，那篇[论文](http://arxiv.org/abs/1502.03167)写得非常清晰，而且[这里](https://youtu.be/gYpoJMlgyXA?list=PLkt2uSq6rBVctENoVBg1TpCC7OQi31AlC&t=3078)也有 Andrej 在课堂上讲解 BatchNorm 的视频。

Btw: it’s called “Batch” Normalization because we perform this transformation and calculate the statistics only for a subpart (a batch) of the entire trainingsset.

顺便一提：它之所以被称为「Batch」Normalization（批量归一化），是因为我们只针对整个训练集的一个子集（即一个 batch）执行这一变换并计算统计量。

## Backpropagation / 反向传播

In this blog post I don’t want to give a lecture in Backpropagation and Stochastic Gradient Descent (SGD). For now I will assume that whoever will read this post, has some basic understanding of these principles. For the rest, let me quote Wiki:

在这篇博文中，我不打算系统讲授反向传播（Backpropagation）和随机梯度下降（SGD）。目前我假设阅读本文的读者对这些基本原理已经有一定了解。对于其余部分，让我引用维基百科的解释：

> Backpropagation, an abbreviation for “backward propagation of errors”, is a common method of training artificial neural networks used in conjunction with an optimization method such as gradient descent. The method calculates the gradient of a loss function with respect to all the weights in the network. The gradient is fed to the optimization method which in turn uses it to update the weights, in an attempt to minimize the loss function.
>
> 反向传播（Backpropagation，即「误差反向传播」的缩写）是一种常与梯度下降等优化方法结合使用的神经网络训练方法。该方法计算损失函数相对于网络中所有权重的梯度，并将梯度传递给优化方法，由优化方法据此更新权重，从而最小化损失函数。

Uff, sounds tough, eh? I will maybe write another post about this topic but for now I want to focus on the concrete example of the backwardpass through the BatchNorm-Layer.

唔，听起来很硬核对吧？我之后也许会再写一篇关于这个主题的文章，但现在我想专注于 BatchNorm 层反向传播这一具体实例。

## Computational Graph of Batch Normalization Layer / Batch Normalization 层的计算图

I think one of the things I learned from the cs231n class that helped me most understanding backpropagation was the explanation through computational graphs. These Graphs are a good way to visualize the computational flow of fairly complex functions by small, piecewise differentiable subfunctions. For the BatchNorm-Layer it would look something like this:

我认为在 CS231n 课程中学到的、最有助于我理解反向传播的知识之一，就是通过计算图（Computational Graphs）来进行解释。计算图是一种很好的方式，能够将相当复杂的函数拆解为一系列小的、分段可微的子函数，从而直观地展示计算流程。对于 BatchNorm 层而言，它的计算图大致如下所示：

![](images/img_02_67e4f5f6.png)

Computational graph of the BatchNorm-Layer. From left to right, following the black arrows flows the forward pass. The inputs are a matrix X and gamma and beta as vectors. From right to left, following the red arrows flows the backward pass which distributes the gradient from above layer to gamma and beta and all the way back to the input.

BatchNorm 层的计算图。从左到右沿黑色箭头方向为前向传播，输入为矩阵 X 以及向量 gamma 和 beta。从右到左沿红色箭头方向为反向传播，它将来自上一层的梯度分配给 gamma 和 beta，并一路回传至输入。

I think for all, who followed the course or who know the technique the forwardpass (black arrows) is easy and straightforward to read. From input `x` we calculate the mean of every dimension in the feature space and then subtract this vector of mean values from every training example. With this done, following the lower branch, we calculate the per-dimension variance and with that the entire denominator of the normalization equation. Next we invert it and multiply it with difference of inputs and means and we have `x_normalized`. The last two blobs on the right perform the squashing by multiplying with the input `gamma` and finally adding `beta`. Et voilà, we have our Batch-Normalized output.

对于上过这门课或了解该技术的读者来说，前向传播（黑色箭头）应该非常直观易懂。从输入 `x` 出发，我们计算特征空间中每个维度的均值，然后从每个训练样本中减去这个均值向量。完成后，沿着下方分支，我们计算每个维度的方差，并由此得到归一化公式的整个分母部分。接着我们对其取倒数，再与输入和均值的差值相乘，就得到了 `x_normalized`。最右侧的两个节点则通过乘以输入 `gamma` 并最终加上 `beta` 来完成缩放和平移。大功告成，我们就得到了经过 Batch Normalization 处理的输出。

A vanilla implementation of the forwardpass might look like this:

前向传播的一个基础实现可能如下所示：

```python
def batchnorm_forward(x, gamma, beta, eps):

  N, D = x.shape

  #step1: calculate mean
  mu = 1./N * np.sum(x, axis = 0)

  #step2: subtract mean vector of every trainings example
  xmu = x - mu

  #step3: following the lower branch - calculation denominator
  sq = xmu ** 2

  #step4: calculate variance
  var = 1./N * np.sum(sq, axis = 0)

  #step5: add eps for numerical stability, then sqrt
  sqrtvar = np.sqrt(var + eps)

  #step6: invert sqrtwar
  ivar = 1./sqrtvar

  #step7: execute normalization
  xhat = xmu * ivar

  #step8: Nor the two transformation steps
  gammax = gamma * xhat

  #step9
  out = gammax + beta

  #store intermediate
  cache = (xhat,gamma,xmu,ivar,sqrtvar,var,eps)

  return out, cache
```

Note that for the exercise of the cs231n class we had to do a little more (calculate running mean and variance as well as implement different forward pass for trainings mode and test mode) but for the explanation of the backwardpass this piece of code will work.
In the cache variable we store some stuff that we need for the computing of the backwardpass, as you will see now!

需要注意的是，在 CS231n 课程的练习中，我们还需要多做一些工作（例如计算滑动平均均值和方差，以及为训练模式和测试模式实现不同的前向传播逻辑），但为了解释反向传播，上面这段代码已经足够。在 `cache` 变量中，我们保存了一些计算反向传播时所需的数据，接下来你就会看到它们的用途！

## The power of Chain Rule for backpropagation / 链式法则在反向传播中的威力

For all who kept on reading until now (congratulations!!), we are close to arrive at the backward pass of the BatchNorm-Layer.
To fully understand the channeling of the gradient backwards through the BatchNorm-Layer you should have some basic understanding of what the [Chain rule](https://en.wikipedia.org/wiki/Chain_rule) is. As a little refresh follows one figure that exemplifies the use of chain rule for the backward pass in computational graphs.

对于一直坚持读到这里的读者（恭喜你！！），我们马上就要进入 BatchNorm 层的反向传播了。为了充分理解梯度是如何反向流过 BatchNorm 层的，你应当对[链式法则](https://en.wikipedia.org/wiki/Chain_rule)有基本的认识。下面用一张图来简单回顾一下链式法则在计算图反向传播中的应用。

![](images/img_03_2b1820d9.png)

The forwardpass on the left in calculates `z` as a function `f(x,y)` using the input variables `x` and `y` (This could literally be any function, examples are shown in the BatchNorm-Graph above). The right side of the figures shows the backwardpass. Receiving `dL/dz`, the gradient of the loss function with respect to `z` from above, the gradients of `x` and `y` on the loss function can be calculate by applying the chain rule, as shown in the figure.

左侧的前向传播使用输入变量 `x` 和 `y` 计算函数 `f(x,y)` 的输出 `z`（这可以是任意函数，上方的 BatchNorm 计算图中就有许多例子）。图右侧展示的是反向传播过程：从上层接收损失函数对 `z` 的梯度 `dL/dz` 后，如图所示，通过应用链式法则即可计算出损失函数分别对 `x` 和 `y` 的梯度。

So again, we only have to multiply the local gradient of the function with the gradient of above to channel the gradient backwards. Some derivatives of some basic functions are listed in the [course material](http://cs231n.github.io/optimization-2/#sigmoid). If you understand that, and with some more basic knowledge in calculus, what will follow is a piece of cake!

因此，我们只需要将函数的局部梯度与来自上层的梯度相乘，就能将梯度反向传递下去。[课程资料](http://cs231n.github.io/optimization-2/#sigmoid)中列出了一些基本函数的导数。只要你理解了这一点，并具备一些基础的微积分知识，接下来的内容就都是小菜一碟！

## Finally: The Backpass of the Batch Normalization / 终于来了：Batch Normalization 的反向传播

In the comments of aboves code snippet I already numbered the computational steps by consecutive numbers. The Backpropagation follows these steps in reverse order, as we are literally backpassing through the computational graph. We will know take a more detailed look at every single computation of the backwardpass and by that deriving step by step a naive algorithm for the backward pass.

在上面代码片段的注释中，我已经用连续的数字对各个计算步骤进行了编号。反向传播正是按逆序执行这些步骤，因为我们实际上是在计算图中反向穿行。接下来，我们将详细审视反向传播中的每一步计算，从而一步步推导出反向传播的朴素算法。

### Step 9 / 第 9 步

![](images/img_04_46beb1c9.png)

Backwardpass through the last summation gate of the BatchNorm-Layer. Enclosed in brackets I put the dimensions of Input/Output

通过 BatchNorm 层最后一个加法门的反向传播。括号内标注了输入/输出的维度。

Recall that the derivative of a function `f = x + y` with respect to any of these two variables is `1`. This means to channel a gradient through a summation gate, we only need to multiply by `1`. For our final loss evaluation, we sum the gradient of all samples in the batch. Through this operation, we also get a vector of gradients with the correct shape for `beta`. So after the first step of backpropagation we already got the gradient for one learnable parameter: `beta`

回想一下，函数 `f = x + y` 对其中任意一个变量的导数都是 `1`。这意味着要让梯度通过加法门，我们只需乘以 `1`。为了计算最终的损失梯度，我们将该批次中所有样本的梯度沿样本维度求和。通过这一操作，我们也正好得到了与 `beta` 形状一致的梯度向量。因此，在反向传播的第一步结束后，我们就已经求出了一个可学习参数的梯度：`beta`。

### Step 8 / 第 8 步

![](images/img_05_1663b726.png)

Next follows the backward pass through the multiplication gate of the normalized input and the vector of gamma.

接下来是归一化输入与向量 gamma 相乘的乘法门的反向传播。

For any function `f = x * y` the derivative with respect to one of the inputs is simply just the other input variable. This also means, that for this step of the backward pass we need the variables used in the forward pass of this gate (luckily stored in the `cache` of aboves function). So again we get the gradients of the two inputs of these gates by applying chain rule (  = multiplying the local gradient with the gradient from above). For `gamma`, as for `beta` in step 9, we need to sum up the gradients over dimension `N`. So we now have the gradient for the second learnable parameter of the BatchNorm-Layer `gamma` and “only” need to backprop the gradient to the input `x`, so that we then can backpropagate the gradient to any layer further downwards.

对于任意函数 `f = x * y`，它对其中一个输入的导数就是另一个输入变量。这也意味着，在这一步反向传播中，我们需要用到该门在前向传播时使用的变量（幸好已经保存在上述函数的 `cache` 中）。同样地，我们通过应用链式法则（即局部梯度乘以来自上层的梯度）得到这两个输入的梯度。对于 `gamma`，和第 9 步中的 `beta` 一样，我们需要沿着维度 `N` 对梯度求和。至此，我们已经得到了 BatchNorm 层第二个可学习参数 `gamma` 的梯度，接下来「只需」将梯度继续反向传播回输入 `x`，从而能够进一步向更下层的网络回传梯度。

### Step 7 / 第 7 步

![](images/img_06_8c17a975.png)

This step during the forward pass was the final step of the normalization combining the two branches (nominator and denominator) of the computational graph. During the backward pass we will calculate the gradients that will flow separately through these two branches backwards.

在前向传播中，这一步是归一化的最后一步，将计算图的两个分支（分子和分母）合并在一起。在反向传播中，我们将分别计算流经这两个分支的梯度。

It’s basically the exact same operation, so lets not waste much time and continue. The two needed variables `xmu` and `ivar` for this step are also stored `cache` variable we pass to the backprop function. (And again: This is one of the main advantages of computational graphs. Splitting complex functions into a handful of simple basic operations. And like this you have a lot of repetitions!)

这本质上与上一步完全相同的运算，因此我们不必浪费太多时间，直接继续。这一步所需的两个变量 `xmu` 和 `ivar` 也都保存在传给反向传播函数的 `cache` 变量中。（再强调一次：这正是计算图的主要优势之一——将复杂函数拆分为少数几个简单基本运算，从而出现大量可复用的重复模式！）

### Step 6 / 第 6 步

![](images/img_07_a944b6c8.png)

This is a "one input-one output" node where, during the forward pass, we inverted the input (square root of the variance).

这是一个「单输入-单输出」节点，在前向传播中，我们对输入（方差的平方根）取了倒数。

The local gradient is visualized in the image and should not be hard to derive by hand. Multiplied by the gradient from above is what we channel to the next step. `sqrtvar` is also one of the variables passed in `cache`.

局部梯度已直观地展示在图中，手算推导并不困难。将其与来自上层的梯度相乘，即可传递到下一步。`sqrtvar` 同样是 `cache` 中传递的变量之一。

### Step 5 / 第 5 步

![](images/img_08_cf04e43c.png)

Again "one input-one output". This node calculates during the forward pass the denominator of the normalization.

又是一个「单输入-单输出」节点。该节点在前向传播时计算归一化的分母部分。

The calculation of the derivative of the local gradient is little magic and should need no explanation. `var` and `eps` are also passed in the `cache`. No more words to lose!

此处局部梯度的求导毫无玄机，无需多言。`var` 和 `eps` 也都保存在 `cache` 中，不必赘述！

### Step 4 / 第 4 步

![](images/img_09_fcaa1f84.png)

Also a "one input-one output" node. During the forward pass the output of this node is the variance of each feature `d for d in [1...D]`.

同样是一个「单输入-单输出」节点。在前向传播中，该节点的输出是每个特征维度 `d for d in [1...D]` 的方差。

The calculation of the derivative of this steps local gradient might look unclear at the very first glance. But it’s not that hard at the end. Let’s recall that a normal summation gate (see step 9) during the backward pass only transfers the gradient unchanged and evenly to the inputs. With that in mind, it should not be that hard to conclude, that a column-wise summation during the forward pass, during the backward pass means that we evenly distribute the gradient over all rows for each column. And not much more is done here. We create a matrix of ones with the same shape as the input `sq` of the forward pass, divide it element-wise by the number of rows (thats the local gradient) and multiply it by the gradient from above.

这一步的局部梯度求导乍看之下可能有些不太直观，但实际上并不难。让我们回想一下，普通的加法门（见第 9 步）在反向传播时只是将梯度原封不动地均匀分配给各个输入。理解了这一点，就不难得出结论：前向传播中的按列求和，在反向传播时意味着针对每一列，将梯度均匀分配给所有行。这里所做的也正是如此：我们创建一个与前向传播输入 `sq` 形状相同的全 1 矩阵，按元素除以行数（这就是局部梯度），再乘以来自上层的梯度。

### Step 3 / 第 3 步

![](images/img_10_390cfab3.png)

This node outputs the square of its input, which during the forward pass was a matrix containing the input `x` subtracted by the per-feature `mean`.

该节点输出其输入的平方，而在前向传播中，这个输入正是输入矩阵 `x` 减去各特征维度均值 `mean` 后的矩阵。

I think for all who followed until here, there is not much to explain regarding the derivative of the local gradient.

我想对于一路跟读到这里的读者来说，关于这个局部梯度的求导已经不需要再多作解释了。

### Step 2 / 第 2 步

![](images/img_11_c2d6eb5d.png)

Now this looks like a more fun gate! two inputs-two outputs! This node subtracts the per-feature mean row-wise of each trainings example `n for n in [1...N]` during the forward pass.

现在这个门看起来有趣多了！双输入、双输出！该节点在前向传播中，按行从每个训练样本 `n for n in [1...N]` 中减去各特征维度的均值。

Okay lets see. One of the definitions of backprogatation and computational graphs is, that whenever we have two gradients coming to one node, we simply add them up. Knowing this, the rest is little magic as the local gradient for a subtraction is as hard to derive as for a summation. Note that for `mu` we have to sum up the gradients over the dimension `N` (as we did before for `gamma` and `beta`).

好，让我们来看看。反向传播和计算图的一条基本定义是：每当有两个梯度汇入同一个节点时，我们只需将它们相加。知道了这一点，其余部分就没什么难度了，因为减法的局部梯度推导起来和加法一样简单。需要注意的是，对于 `mu`，我们必须沿着维度 `N` 对梯度求和（就像前面处理 `gamma` 和 `beta` 时那样）。

### Step 1 / 第 1 步

![](images/img_12_b151de75.png)

The function of this node is exactly the same as of step 4. Only that during the forward pass the input was `x` - the input to the BatchNorm-Layer and the output here is `mu`, a vector that contains the mean of each feature.

这个节点的功能与第 4 步完全相同。唯一区别在于，前向传播时这里的输入是 `x`（即 BatchNorm 层的输入），输出是 `mu`（包含每个特征均值的向量）。

As this node executes the exact same operation as the one explained in step 4, also the backpropagation of the gradient looks the same. So let’s continue to the last step.

由于该节点执行的操作与第 4 步中解释的完全一致，因此梯度的反向传播方式也完全相同。让我们继续看最后一步。

### Step 0 - Arriving at the Input / 第 0 步 — 抵达输入端

![](images/img_13_70569ec4.png)

I only added this image to again visualize that at the very end we need to sum up the gradients `dx1` and `dx2` to get the final gradient `dx`. This matrix contains the gradient of the loss function with respect to the input of the BatchNorm-Layer. This gradient `dx` is also what we give as input to the backwardpass of the next layer, as for this layer we receive `dout` from the layer above.

我放上这张图只是为了再次直观展示：在最后一步，我们需要将梯度 `dx1` 和 `dx2` 相加，以得到最终梯度 `dx`。这个矩阵包含了损失函数相对于 BatchNorm 层输入的梯度。正如本层从上一层接收 `dout` 一样，这个梯度 `dx` 也将作为输入传递给下一层的反向传播过程。

Putting together every single step the naive implementation of the backwardpass might look something like this:

把上述每一步组合起来，反向传播的朴素实现大致如下所示：

```python
def batchnorm_backward(dout, cache):

  #unfold the variables stored in cache
  xhat,gamma,xmu,ivar,sqrtvar,var,eps = cache

  #get the dimensions of the input/output
  N,D = dout.shape

  #step9
  dbeta = np.sum(dout, axis=0)
  dgammax = dout #not necessary, but more understandable

  #step8
  dgamma = np.sum(dgammax*xhat, axis=0)
  dxhat = dgammax * gamma

  #step7
  divar = np.sum(dxhat*xmu, axis=0)
  dxmu1 = dxhat * ivar

  #step6
  dsqrtvar = -1. /(sqrtvar**2) * divar

  #step5
  dvar = 0.5 * 1. /np.sqrt(var+eps) * dsqrtvar

  #step4
  dsq = 1. /N * np.ones((N,D)) * dvar

  #step3
  dxmu2 = 2 * xmu * dsq

  #step2
  dx1 = (dxmu1 + dxmu2)
  dmu = -1 * np.sum(dxmu1+dxmu2, axis=0)

  #step1
  dx2 = 1. /N * np.ones((N,D)) * dmu

  #step0
  dx = dx1 + dx2

  return dx, dgamma, dbeta
```

**Note:** This is the naive implementation of the backward pass. There exists an alternative implementation, which is even a bit faster, but I personally found the naive implementation way better for the purpose of understanding backpropagation through the BatchNorm-Layer. [This well written blog post](http://cthorey.github.io./backpropagation/) gives a more detailed derivation of the alternative (faster) implementation. However, there is a much more calculus involved. But once you have understood the naive implementation, it might not be to hard to follow.

注：这是反向传播的朴素实现。实际上还存在另一种实现方式，速度甚至会更快一些，但我个人认为朴素实现对于理解 BatchNorm 层的反向传播要友好得多。[这篇写得很好的博文](http://cthorey.github.io./backpropagation/)对那种更快的替代实现给出了更详细的推导，不过其中涉及的微积分推导要多得多。但只要你理解了这里的朴素实现，看懂那篇文章应该也不会太难。

# Some final words / 写在最后

First of all I would like to thank the team of the cs231n class, that gratefully make all the material freely available. This gives people like me the possibility to take part in high class courses and learn a lot about deep learning in self-study.
(Secondly it made me motivated to write my first blog post!)

首先，我要感谢 CS231n 课程团队慷慨地将所有课程资料免费公开，这让像我一样的人有机会参与顶尖课程的学习，并通过自学掌握大量深度学习知识。（其次，这也激励我写下了自己的第一篇博客！）

And as we have already passed the deadline for the second assignment, I might upload my code during the next days on github.

另外，由于第二次作业的截止日期已经过去，我可能会在未来几天把我的代码上传到 GitHub。
