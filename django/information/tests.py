#encoding: utf-8

from __future__ import unicode_literals, print_function
from django.test import TestCase
from .utils import _email_substr, _check_result_query
import information.utils as utils
import os


class ResultsQuery(TestCase):
    def setUp(self):
        self.store_dir = utils.RESULTS_RESPONSE
        utils.RESULTS_RESPONSE = ''
        open(utils.RESULTS_RESPONSE + '1', 'w').close()
        open(utils.RESULTS_RESPONSE + '2_получены по test@gmail.com', 'w').close()

    def tearDown(self):
        os.remove(utils.RESULTS_RESPONSE + '1')
        utils.RESULTS_RESPONSE = self.store_dir

    def test_email_finder(self):
        email_str = 'результаты отправлены на test@gmail.com'
        email_get = _email_substr(email_str)
        self.assertEqual('test@gmail.com', email_get)
        email_str = 'str without email'
        email_get = _email_substr(email_str)
        self.assertEqual(email_get, None)

    def test_find_response(self):
        self.assertEqual(_check_result_query('1'), '1')
        self.assertEqual(_check_result_query('0'), None)

        self.assertEqual(_check_result_query('2', 'test@gmail.com'), '2_получены по test@gmail.com')
        self.assertEqual(_check_result_query('2', 'test1@gmail.com'), None)
        self.assertEqual(_check_result_query('2'), None)

