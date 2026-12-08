# 超星学习通图书馆座位预约（seatengine 版）

适配 `reserve.chaoxing.com` 新版座位预约系统，支持滑块验证码自动识别，通过 GitHub Actions 定时自动抢座。

## 部署方式

### GitHub Actions（推荐）

1. **Fork 本仓库** 或直接使用
2. **修改 `config.json`**，填入你的预约信息（账号密码留空或用占位符）
3. **配置 Secrets**：在 Settings → Secrets and variables → Actions 中添加：
   - `USERNAMES`：你的学号
   - `PASSWORDS`：你的密码
4. 确认工作流文件位于仓库的默认分支；Fork 后在 Actions 页面启用工作流。
5. cron 为 UTC `50 3 * * *`，即每天北京时间 **11:50** 启动；程序使用北京时间等待至 **12:00** 后预约次日座位，**12:01** 停止新的提交。GitHub Actions 的定时调度可能延迟，不能保证准点启动。
6. 手动运行前可用 `python main.py --action --check` 检查配置和 Secrets 是否齐全；此命令不会登录或预约。缺少 Secrets 或预约失败时，工作流会显示失败。

### 本地部署

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python main.py            # 正式运行
```

如果不使用虚拟环境，请将上述命令中的 `python` 和 `pip` 替换为 `python3` 和 `python3 -m pip`。

如果 Homebrew Python 安装依赖时出现证书验证错误，可执行以下命令后重试安装：

```bash
export SSL_CERT_FILE="$(python3 -c 'import certifi; print(certifi.where())')"
python -m pip install -r requirements.txt
```

## 配置说明

本部署预约花津校区-花津2楼北-教师教育阅览室（房间 `11228`）的 `053` 号座位。
`weekly_times` 和 `daysofweek` 均按实际使用日期的星期选择，预约次日时会自动提前一天运行：

| 使用日期 | 预约时段 |
| --- | --- |
| 周一、周二、周三 | 14:00–22:00 |
| 周四 | 10:00–22:00 |
| 周五 | 18:00–22:00 |
| 周六、周日 | 08:00–22:00 |

手动触发工作流时默认勾选 `check_only`，仅验证配置，不会提交预约；定时触发时正常执行预约。
GitHub Actions 应启用在自己的 Fork 仓库。账号密码仅放在该仓库的 Actions Secrets 中，分别为 `USERNAMES` 和 `PASSWORDS`。

```json
{
    "reserve": [
        {
            "username": "xxxxxxxxxx",
            "password": "xxxxxxxxx",
            "time": ["09:00","22:00"],
            "roomid": "11229",
            "seatid": ["175"],
            "daysofweek": ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
        }
    ]
}
```

## 关键参数（main.py）

```python
SLEEPTIME = 0.15       # 抢座间隔（秒）
STARTTIME = "12:00:00" # 北京时间开始预约
ENDTIME = "12:01:00"   # 截止时间（学校开放时间+1分钟）
ENABLE_SLIDER = True   # 滑块验证码
MAX_ATTEMPT = 100      # 单个座位每轮最大重试次数（受截止时间限制）
RESERVE_NEXT_DAY = True # 预约次日；False 为当天
```

## License

MIT
