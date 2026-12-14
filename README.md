# Invoice Preview Check · 开票预览核对工具

A small offline Python CLI for checking a single-rate gross/net split and detecting stale invoice previews.

在人工复核或 AI 辅助录入后，核对单一税率下的价税拆分，并检查手头的预览是否仍是之前核对的版本。仅使用 Python 3.11+ 标准库，无需联网。

## 用虚构数据试跑

    python invoice_check.py 105.00 5 1
    python -m unittest -v

三个参数依次为含税金额、百分数税率、资料版本号。示例得到不含税金额 100.00、税额 5.00 和一串 fingerprint。金额和税率最多两位小数。程序以整数分计算，先将不含税金额四舍五入至分，再用含税总额减去该金额得到税额。费率由调用方提供，示例仅用于测试。

## 复核同一份预览

    python invoice_check.py 105 5 1 --file demo.png
    python invoice_check.py 105 5 1 --file demo.png --expect FINGERPRINT

将 demo.png 换成本地预览文件，将 FINGERPRINT 换成首次核对时另行保存的 fingerprint。资料变动时由调用方递增版本号。两次都应指定文件，省略文件时仅检查金额、税率和版本。程序按文件字节计算 SHA-256，重新压缩图片也会改变指纹。

退出码 0 表示计算成功或指纹一致，1 表示指纹不同，2 表示参数或文件错误。遇到不一致时应重新人工核对。

指纹不能证明审批人身份或文件真实性。工具不读取图片文字、不判断适用税率、不处理多税率或红字发票，也不执行审批、开票或发送。提交问题时请使用虚构样例，勿附真实票据和客户信息。

## License

MIT
