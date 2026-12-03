# R5 首批归档准备证据
父提交 32b8c247139121c8ee08c9ffb6c8ffbe7292735e。本地原ZIP 362028字节，SHA256 ddf5dc6e6726d9363aff5ed1b252fd73acc6873c01c66f66bbe84a600029b557；ZIP CRC及18份内容SHA256全部匹配；19份原件（含清单）与本地目录逐字节一致。文本原件扫描未命中常见密钥标记/邮箱模式，不等于完整安全审核。20个原件对象（含ZIP）通过无损Base64传输，create_blob返回SHA与本地Git对象摘要20/20一致。实际远端回读须提交后执行。

|文件|Git blob SHA|
|---|---|
|StudyWeave-R5-first-slice-research.zip|0cab03f8da39ce042f50e0ca8020aafc0f906ffc|
|00-README.md|aeeb8b48564281f37c3b91de6d3b4f23c2c4029a|
|01-action-id-crosswalk.csv|b357f6e139d2453c3a9ce604dad2957aa276f57d|
|02-O07-field-binding.csv|45c1990cb743a0deda76d09d0b22e8c50bd11add|
|03-precise-action-samples.csv|eac9bc724620ea0a1a01944a04c746a4eeca66c6|
|04-event-binding-candidates.csv|4efcfc95ba515be605473e4c7c758d13abd5dc97|
|05-scene-binding-catalog.csv|bd3fd1eabd0d912c51376304ed0df4642e89100f|
|06-lru-trace.json|f47cf96a049249e3220cc3895b2ef5a830974620|
|07-avl-trace.json|add3aa091147dbb1b8448d0573b05cef66e75211|
|08-control-trace.json|95c47d32fbee8eb8e0ca0f24e923c31d0c5de81c|
|09-lru-reference.gif|9edc1ac786063d35a7e5f552ef775224c188d9e1|
|10-avl-reference.gif|54084290f74a171ea2fd288c60fc9f75c1b35c41|
|11-control-reference.gif|a21932a2853d06af89ac95f4aea5eb5311b6c61d|
|12-reference-results.json|c670d9613501ec5df4001974251a86049946bf80|
|13-source-register.csv|b7ffc3a2c9f887ce9d6f4a517cdfd1c3dac659ce|
|14-three-track-contract.md|f0870d0e3af082f8decf19a943dacd3b46bfbedd|
|15-storyboards-and-acceptance.md|08832ce3ec0ce0dac312a2ce03542359988c463f|
|16-acceptance.csv|619cdc04cbb6abeb0d553ac727acd38cc65ecf88|
|17-animation-gallery.html|a8cb774fe21e23c8a8c890d3d46d87a012ba3d7b|
|SHA256SUMS.txt|6bdec893a9c79d122fe38e3ef9b5d315b6907dd3|

## 实际远端回读回执
固定提交 d10540d78e895c5b12db29370c77fef7e8026396，树 c4884335710997f301cab597e5c57cca9c7dc1fb。20/20原件对象逐文件读取Base64，与本地原始字节的无损传输文本逐字符比较一致，Git Blob SHA 20/20一致；本地ZIP CRC、18/18摘要及19份目录原件已独立核验，故远端原始内容一致。本轮未单独完成远端SHA256全量重算（单次工具调用上限），采用直接原始字节等价核验，不将其冒充独立SHA256重算。提交差异22新增/1索引修改；签核与索引已回读，main 08449e5cb1e7a3bd33598e3d66a16cf44fdaaff6 不变。归档验收通过，R5剩余纯产品研究恢复。OWNER-02 Q7暂缓、OWNER-CROSS 0/24、LEARN-CROSS及S7门保持；10 PAUSED/0 READY，不开发业务代码，不恢复实施。新增研究单独征求入库授权。
