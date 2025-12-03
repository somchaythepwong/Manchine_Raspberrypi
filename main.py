import logging
import subprocess
import time
import requests
from escpos.printer import Network
from requests.exceptions import HTTPError

LOG_LEVEL = logging.INFO
#LOG_LEVEL = logging.DEBUG
#LOG_FILE = "qrlog"
LOG_FILE = "/home/nt/nose_tea_qr_pi/qrlog"
LOG_FORMAT = "%(asctime)s %(levelname)s %(message)s"
logging.basicConfig(filename=LOG_FILE, format=LOG_FORMAT, level=LOG_LEVEL)
BRANCH = "siam-center"
API_KEY = "b6b2bd547880458e84f123d2991c737"


def fetch_data(branch, limit):
    try:
        url = f'https://noseteacloud.com/api/v1/print/{branch}/{limit}/0'
        response = requests.get(url, headers={"API_KEY": API_KEY})
        response.raise_for_status()
        # access JSOn content
        jsonResponse = response.json()
        logging.info(jsonResponse)
        return jsonResponse

    except HTTPError as http_err:
        logging.error(f'HTTP error occurred: {http_err}')
        time.sleep(30)
        pass
    except Exception as err:
        logging.error(f'Other error occurred: {err}')
        time.sleep(30)
        pass

def printed(id):
    try:
        url = f'https://noseteacloud.com/api/v1/item/{id}'
        response = requests.delete(url, headers={"API_KEY": API_KEY})
        response.raise_for_status()

    except HTTPError as http_err:
        logging.error(f'HTTP error occurred: {http_err}')
        time.sleep(30)
        pass
    except Exception as err:
        logging.error(f'Other error occurred: {err}')
        time.sleep(30)
        pass


def get_branch():
    try:
        url = f'https://noseteacloud.com/api/v1/device/{BRANCH}'
        response = requests.get(url, headers={"API_KEY": API_KEY})
        response.raise_for_status()
        jsonResponse = response.json()
        logging.info(jsonResponse)
        return jsonResponse

    except HTTPError as http_err:
        print_output("Cannot get branch")
        logging.error(f'HTTP error occurred: {http_err}')
        time.sleep(30)
        pass
    except Exception as err:
        print_output(err)
        logging.error(f'Other error occurred: {err}')
        time.sleep(30)
        pass


def init(branch):
    try:
        url = f'https://noseteacloud.com/api/v1/init/{branch}'
        response = requests.delete(url, headers={"API_KEY": API_KEY})
        response.raise_for_status()
    except HTTPError as http_err:
        print_output("Cannot get branch")
        logging.error(f'HTTP error occurred: {http_err}')
        time.sleep(30)
        pass
    except Exception as err:
        print_output(err)
        logging.error(f'Other error occurred: {err}')
        time.sleep(30)
        pass


def get_printer():
    return Network("192.168.1.202")


def print_output(text):
    p = get_printer()
    p.text(text)
    p.cut()
    p.close()


def print_on_start():
    p = get_printer()
    p.text(BRANCH)
    p.cut()
    p.close()
    logging.info("Test printing success!")


def print_label(order):
    p = get_printer()
    p.set(align="left", font='a', custom_size=True, width=1, height=1, bold=True)
    p.textln("      ORDER NUMBER : "+order["order_no"])
    p.textln("      NUMBER OF GLASSES : "+str(order["no"])+"/"+str(order["total"]))
    p.ln(1)
    p.textln("      "+order["name"])
    if order['option']:
        for option in order['option']:
            p.textln("      +"+option['name'])
    p.set(align="center")
    p.qr(order["qr_code"], size=3, center=True)
    p.cut("full")
    p.close()
    printed(order["id"])
    logging.info("print => " + order["qr_code"])


# lunch
# find our device
def check_internet_connection():
    try:
        subprocess.check_output(["ping", "-c", "1", "192.168.1.202"])
        return True
    except subprocess.CalledProcessError:
        logging.error("No internet")
        return False


while (True):
    if check_internet_connection():
        print_on_start()
        device = get_branch()
        if device["ok"]:
            branch = device["device"]
            init(branch)
            while (True):
                try:
                    orders = fetch_data(branch["branch"],10)
                    if int(orders['total_count']) == 0:
                        time.sleep(15)
                    else:
                        for order in orders['labels']:
                            print_label(order)
                except Exception as err:
                    print_output(err)
                    time.sleep(30)
                    logging.error(f'Other error occurred: {err}')
        else:
            logging.error("cannot get branch")
            time.sleep(30)
            print_output("cannot get branch")
    else:
        logging.error("Printer not found")
        time.sleep(30)
