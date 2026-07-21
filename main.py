import json, time, argparse, os, logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
from utils import reserve, get_user_credentials

get_current_time = lambda action: time.strftime("%H:%M:%S", time.localtime(time.time() + (8*3600 if action else 0)))

SLEEPTIME = 0.2
ENDTIME = "12:01:00"
ENABLE_SLIDER = True
MAX_ATTEMPT = 20
RESERVE_NEXT_DAY = True

def main(users, action=False):
    t = get_current_time(action)
    logging.info(f"start {t} action={action}")
    if action: usernames, passwords = get_user_credentials(action)
    else: usernames = passwords = None

    for index, user in enumerate(users):
        username, password, times, roomid, seatid, daysofweek = user.values()
        if action: username, password = usernames.split(",")[index], passwords.split(",")[index]
        if time.strftime("%A", time.localtime(time.time() + (8*3600 if action else 0))) not in daysofweek: continue

        s = reserve(SLEEPTIME, MAX_ATTEMPT, ENABLE_SLIDER, RESERVE_NEXT_DAY)
        s.get_login_status(); s.login(username, password)
        s.requests.headers.update({"Host": "reserve.chaoxing.com"})

        # 12:00前预热验证码
        captcha_hint = ""
        if ENABLE_SLIDER:
            captcha_hint = s._solve_captcha()
            logging.info(f"Captcha prewarmed")

        while t < ENDTIME:
            s.max_attempt = MAX_ATTEMPT  # 每轮重置次数，确保不停抢
            suc = s.submit(times, roomid, seatid, action, captcha_hint)
            captcha_hint = ""  # 后续循环重新解
            print(f"time={t} success={[suc]}")
            if suc: print("reserved successfully!"); return
            t = get_current_time(action)

if __name__ == "__main__":
    config_path = os.path.join(os.path.dirname(__file__), "config.json")
    parser = argparse.ArgumentParser()
    parser.add_argument("-u", "--user", default=config_path)
    parser.add_argument("-m", "--method", default="reserve", choices=["reserve", "debug", "room"])
    parser.add_argument("-a", "--action", action="store_true")
    args = parser.parse_args()
    with open(args.user) as f:
        usersdata = json.load(f)["reserve"]
    if args.action:
        us, pw = get_user_credentials(args.action)
        for i, u in enumerate(usersdata):
            u["username"] = us.split(",")[i]
            u["password"] = pw.split(",")[i]
    main(usersdata, args.action)
