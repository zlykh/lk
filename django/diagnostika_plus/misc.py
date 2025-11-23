# encoding: utf-8
from __future__ import unicode_literals
__author__ = 'Pavel Romanyuk'


def get_num_ending(number, end_array):
    number %= 100
    if 11 <= number <= 19:
        return end_array[2]
    else:
        number %= 10
        if number == 0:
            return end_array[2]
        elif number == 1:
            return end_array[0]
        elif number <= 4:
            return end_array[1]
        else:
            return end_array[2]
