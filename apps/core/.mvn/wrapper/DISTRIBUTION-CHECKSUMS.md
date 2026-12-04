# Maven Wrapper distribution checksums (A0-SC-03 remediation, partial)

Distribution: apache-maven-3.8.7-bin.zip
distributionUrl in maven-wrapper.properties (Maven Central):
https://repo.maven.apache.org/maven2/org/apache/maven/apache-maven/3.8.7/apache-maven-3.8.7-bin.zip

Official SHA-512 (source: Apache Archive, HTTP 200, verified 128-hex):
https://archive.apache.org/dist/maven/maven-3/3.8.7/binaries/apache-maven-3.8.7-bin.zip.sha512

SHA512 (lowercase hex):
c687fcdc3890bcf0f9f9dbc42ceded21dc80f0dcc5541c28912a99224694793f6e437998e46b5939bd314178865263c62a069c6c6f15d1d0541eea75748c46fd

## 为什么不填 distributionSha256Sum
maven-wrapper 3.3.2 的属性只支持 distributionSha256Sum（SHA-256）。
Apache Archive 对该发行包只发布 .sha512（.sha256 路径 404），无法从
SHA-512 反推 SHA-256，**禁止伪造或混用摘要算法**。因此本文件如实记录
已核实的 SHA-512，并给出可在干净环境执行的验证命令。

## 验证方法（干净环境，需网络）
1. 下载发行包：
   curl -fL -o apache-maven-3.8.7-bin.zip \
     https://repo.maven.apache.org/maven2/org/apache/maven/apache-maven/3.8.7/apache-maven-3.8.7-bin.zip
2. 计算并比对上面的 SHA-512：
   sha512sum apache-maven-3.8.7-bin.zip

## 剩余缺口
- 若要启用 wrapper 自动校验（distributionSha256Sum），需取得 Apache 官方
  SHA-256 摘要后填入；在当前网络下该 sidecar 不可用（404/超时），未取得前不写。
- wrapperUrl 的 maven-wrapper-3.3.2.jar 同样缺校验值：Maven Central 对该
  构件返回 404，未取得可信摘要前不填写。
- 本文件是准备/证据，不代表门禁关闭；A0 独立验收仍由 ChatGPT 复核。
