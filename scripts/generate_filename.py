from datetime import datetime
import re
import time

_last_timestamp = None

def generate_timestamp() -> str:
    """返回本机当前时区的毫秒级时间戳：yyyyMMdd_HHmmss_SSS。"""
    global _last_timestamp

    while True:
        now = datetime.now().astimezone()
        timestamp = now.strftime("%Y%m%d_%H%M%S_%f")[:-3]
        if timestamp != _last_timestamp:
            _last_timestamp = timestamp
            return timestamp
        time.sleep(0.001)

def sanitize_filename_part(value: str) -> str:
    """清理 Windows/Linux 文件名中的非法字符和空白。"""
    value = re.sub(r'[\\/:*?"<>|]', '', value)
    value = re.sub(r'\s+', '', value)
    return value or "未知"

def build_filename(company: str, role_round: str) -> str:
    """生成：yyyyMMdd_HHmmss_SSS_公司_岗位或方向_面试轮次.json"""
    timestamp = generate_timestamp()
    company = sanitize_filename_part(company or "未知公司")
    role_round = sanitize_filename_part(role_round)
    return f"{timestamp}_{company}_{role_round}.json"

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("company")
    parser.add_argument("role_round")
    args = parser.parse_args()

    print(build_filename(args.company, args.role_round))

# 调用
# python scripts/generate_filename.py "字节跳动" "前端一面"