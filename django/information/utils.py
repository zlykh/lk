#encoding: utf-8
import os.path
import glob
import datetime, time
import logging

RESULTS_BASE = '/app/results/'
RESULTS_QUERY = RESULTS_BASE + 'queries/'
RESULTS_RESPONSE = RESULTS_BASE + 'responses/'

def _email_substr(str_):
    words = str_.split(' ')
    for word in words:
        if '@' in word:
            return word
    return None


def _check_result_query(code, email=None):
    res = None
    found_dir = RESULTS_RESPONSE + (str(code)+'*')
    try:
        for f in glob.glob(found_dir):
            f = os.path.basename(f)
            info = f.split('_')
            if (email is None) and ((len(info) == 1) or ('@' not in info[1])):
                return f
            if email is not None:
                email_ready = _email_substr(info[1])
                if (email == email_ready) or ('@' not in info[1]):
                    return f
    except Exception as e:
        logging.error(str(e) + '_check_result_query')
    return res


def __make_answer(filename):
    try:
        tmp = filename.split('_')
    except Exception as e:
        tmp = []
    if len(tmp) == 1:
        return ('url', tmp[0])
    elif len(tmp) > 1:
        if '@' in tmp[1]:
            return ('email', tmp[1])
        else:
            return ('not_ready', tmp[1])
    else:
        return ('error', 'Сервер не отвечает')


def __create_request(code, email=None):
    filename = RESULTS_QUERY + code
    filename += ('_' + email) if email is not None else ''
    if not os.path.isfile(filename):
        try:
            open(filename, 'w').close()
        except Exception as e:
            logging.error(str(e)+' in func: create_request')


def query_results(code, email=None):
    """
    Return cortege with status and description for results which requested by code.

    :param code: 13 digits request code
    :param email: if results are queried by email - pass email
    :return: c
    """
    # check file existence
    res = _check_result_query(code, email)
    if res is not None:
        return __make_answer(res)
    else:
        __create_request(code, email)
        time_start = datetime.datetime.now()
        curr_time  = datetime.datetime.now()
        while (curr_time-time_start).seconds < 15:
            curr_time = datetime.datetime.now()

            res = _check_result_query(code, email)
            if res is not None:
                return __make_answer(res)
            time.sleep(1)
        else:
            return ('error', 'Сервер не отвечает. Повторите позже')


