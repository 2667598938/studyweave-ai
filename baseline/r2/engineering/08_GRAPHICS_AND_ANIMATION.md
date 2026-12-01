# 图形、动画与可交互教学引擎

## 技术选择
CSS负责基础布局/过渡；SVG负责小规模可访问图形，Canvas用于密集图元，Three.js仅用于确需三维的空间实验，D3用于布局与比例尺，JSXGraph用于数学交互，ECharts用于报告，KaTeX用于公式。GSAP或Web Animations选一个主时间轴方案；Lottie/Rive只在适合的预制动效中采用，不做真实算法计算。高负载计算Web Worker，WASM仅在基准证明必要后引入。所有视觉资产与渲染依赖固定版本和许可证，离线核心组件不依赖公共CDN。

## 核心接口
```ts
interface SceneEngine<P,S,E> {
  validate(params: P): {ok: boolean; errors: string[]}
  initial(params: P, seed: number): S
  step(state: S): {next: S; event: E; done: boolean}
  serialize(state: S): string
  restore(snapshot: string): S
}
interface SceneRenderer<S> { render(state:S, progress:number):void; dispose():void }
```
状态计算必须纯粹、可复现，不读取屏幕帧率；渲染只消费snapshot与插值，不能修改学科状态。事件 `compare/swap/visit/call/return/emit/parameter_changed` 有seq与对象ID。每N步保存快照，回退从最近快照重放；切换参数重置trace，不沿用不兼容状态。播放、暂停、单步、回退、倍速、重置是统一控制器；隐藏页面暂停动画，恢复不跳过教学事件。Worker消息含requestId、sceneVersion、params、seed；新请求取消旧结果，过期结果丢弃。动画速度不改变数值积分步长和算法输出。

## 场景DSL安全边界
场景由已注册组件、版本、参数、步骤、讲解、预测题、提示级别、可访问文本构成。AI只生成数据；Schema验证、组件版本校验、参数域限制、最大步骤/对象/时长/内存限制、来源审核。禁止任意脚本、网络、文件、动态import和用户私有数据作为外链。动态组件只允许预编译白名单。内容安全检查不能仅依赖字符串过滤。

## 样板：二叉树中序遍历
输入为节点ID、value、left/right；必须无环、每节点最多一个父节点、根唯一。空树输出空；重复value按ID区分。用显式调用栈记录enter/left/visit/right/return，输出不依赖动画。分镜：预测下个输出→高亮代码行→树节点移动高亮→栈帧push/pop→输出序列→独立变式。预期树4,2,6,1,3,5,7中序输出1..7。测试空树、单节点、链状树、无效环、重新载入同seed、每一步回退、倍速不改输出。

## 样板：矩阵变换
参数a,b,c,d限定合理范围，映射(x,y)→(ax+by,cx+dy)，det=ad-bc，面积倍率|det|，负det方向反转，det=0秩降（全零矩阵为点）。原图和变换图以不同线型显示；基向量、面积、公式实时联动。测试单位阵、旋转、剪切、反射、奇异和全零；精确/浮点容差由数值协议明确。

## 样板：二阶控制
标准传递函数 ωn²/(s²+2ζωn s+ωn²)，限定ωn>0，ζ≥0；ζ=0无衰减，ζ=1临界，ζ>1过阻尼，使用适用解析式或数值解。显示阶跃响应及已定义的超调/调节时间（未收敛显示未知），不把固定短时间窗口误认稳态。与独立参考解或解析样例在选定网格误差阈值内比较。用户可暂停、参数联动、保存同seed轨迹。

## 性能与教学验收
性能采集帧间隔分布、长任务、掉帧、内存增长、输入响应；记录设备/浏览器/数据规模。候选60FPS主流设备，30FPS降级，不能只报平均。静态等价状态表、键盘控制、减动效、色觉友好；所有播放控件真实可用。新颖性来自多表达、对照、反例、挑战，不是装饰。用户研究比较图文/普通动画/交互/AI引导；同时看独立、迁移、延迟复测与时间，避免只看使用时长。
