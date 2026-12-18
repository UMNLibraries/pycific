import re
from typing import Self

import pytest
from returns.result import Failure, Result, Success

from pycific.validated import ValidatedStr, ValidationError

class NumericStr(ValidatedStr):
    def _validate(self) -> Self:
        if not re.match(r'^\d{1,5}$', self):
            raise ValueError(f'NumericStr value {self} is invalid: must be one to five characters, all digits')
        return self

class StrInList(ValidatedStr):
    def _validate(self, valid_list:list) -> Self:
        if not self in valid_list:
            raise ValueError(f'Value {self} is invalid for StrInList: must be in list {valid_list}')
        return self

def test_types():
    numstr = NumericStr('123')
    for type in [str, ValidatedStr, NumericStr]:
        assert isinstance(numstr, type)
    assert numstr == '123'

    str_in_list = StrInList('foo', valid_list=['foo','bar'])
    for type in [str, ValidatedStr, StrInList]:
        assert isinstance(str_in_list, type)
    assert str_in_list == 'foo'

def test_revalidation():
    str_in_list = StrInList('foo', valid_list=['foo','bar'])
    revalidated_str_in_list = StrInList(str_in_list, valid_list=['foo','bar'])
    for type in [str, ValidatedStr, StrInList]:
        assert isinstance(revalidated_str_in_list, type)
    # Revalidating an instance of a ValidatedStr subclass against its own class
    # should return the same instance, instead of creating a new one:
    assert revalidated_str_in_list is str_in_list
    # ...and should leave its values unchanged:
    assert revalidated_str_in_list == str_in_list

def test_int_input():
    numstr = NumericStr(123)
    for type in [str, ValidatedStr, NumericStr]:
        assert isinstance(numstr, type)
    assert numstr == '123'
    assert not isinstance(numstr, int)

def test_invalid_value():
    with pytest.raises(ValidationError):
        NumericStr('bogus')

    with pytest.raises(ValidationError):
        StrInList('baz', valid_list=['foo','bar'])

def test_factory():
    match NumericStr.factory('123'):
        case Success(NumericStr() as numstr):
            assert isinstance(numstr, NumericStr)
        case Failure(ValidationError as should_not_happen):
            raise should_not_happen

    match StrInList('foo', valid_list=['foo','bar']):
        case Success(NumericStr() as str_in_list):
            assert isinstance(numstr, StrInList)
        case Failure(ValidationError as should_not_happen):
            raise should_not_happen

    match NumericStr.factory('bogus'):
        case Success(NumericStr() as invalid_numeric_str):
            raise Exception(f'Attempt to validate {invalid_numeric_str} should have raised an exception')
        case Failure(ValidationError as validation_error):
            assert isinstance(validation_error, Exception)

    match StrInList.factory('baz', valid_list=['foo','bar']):
        case Success(StrInList() as invalid_str_in_list):
            raise Exception(f'Attempt to validate {invalid_str_in_list} should have raised an exception')
        case Failure(ValidationError as validation_error):
            assert isinstance(validation_error, Exception)
