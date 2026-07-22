import argparse
import json
import logging
import os
import time

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
from utils import reserve, get_user_credentials

SLEEPTIME = 0.15
ENDTIME = "12:01:00"
ENABLE_SLIDER = True
MAX_ATTEMPT = 100
RESERVE_NEXT_DAY = True


def get_current_time(action):
    offset = 8 * 3600 if action else 0
    return time.strftime("%H:%M:%S", time.localtime(time.time() + offset))


def get_current_weekday(action):
    offset = 8 * 3600 if action else 0
    return time.strftime("%A", time.localtime(time.time() + offset))


def load_user(users, action):
    if len(users) != 1:
        raise ValueError("此脚本仅支持一个 reserve 用户配置")

    user = users[0].copy()
    required_fields = {"username", "password", "time", "roomid", "seatid", "daysofweek"}
    missing = required_fields - user.keys()
    if missing:
        raise ValueError(f"缺少配置项: {', '.join(sorted(missing))}")
    if len(user["time"]) != 2 or not user["seatid"] or not user["daysofweek"]:
        raise ValueError("time、seatid 或 daysofweek 配置无效")

    if not action:
        return user

    usernames, passwords = get_user_credentials(action)
    username = usernames.strip()
    password = passwords.strip()
    if not username or not password or "," in username or "," in password:
        raise ValueError("USERNAMES 和 PASSWORDS 必须各提供一组非空凭据")
    user.update(username=username, password=password)
    return user


def main(user, action=False):
    logging.info("start %s action=%s", get_current_time(action), action)
    if get_current_weekday(action) not in user["daysofweek"]:
        logging.info("今天不在预约日期，跳过")
        return False

    s = reserve(SLEEPTIME, MAX_ATTEMPT, ENABLE_SLIDER, RESERVE_NEXT_DAY)
    if not s.get_login_status() or not s.login(user["username"], user["password"])[0]:
        logging.error("登录失败，跳过本次预约")
        return False
    s.requests.headers.update({"Host": "reserve.chaoxing.com"})

    captcha_hint = ""
    if ENABLE_SLIDER:
        captcha_hint = s._solve_captcha()
        logging.info("验证码已预热")

    while get_current_time(action) < ENDTIME:
        if s.submit(user["time"], user["roomid"], user["seatid"], action, captcha_hint):
            logging.info("预约成功")
            return True

    logging.info("本次预约结束，未成功")
    return False

if __name__ == "__main__":
    config_path = os.path.join(os.path.dirname(__file__), "config.json")
    parser = argparse.ArgumentParser()
    parser.add_argument("-u", "--user", default=config_path)
    parser.add_argument("-m", "--method", default="reserve", choices=["reserve", "debug", "room"])
    parser.add_argument("-a", "--action", action="store_true")
    args = parser.parse_args()
    with open(args.user) as f:
        usersdata = json.load(f).get("reserve", [])
    try:
        userdata = load_user(usersdata, args.action)
    except (ValueError, TypeError) as exc:
        parser.error(str(exc))
    main(userdata, args.action)
