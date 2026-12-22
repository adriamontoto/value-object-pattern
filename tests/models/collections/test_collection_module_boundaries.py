from importlib import import_module
from inspect import isclass, isfunction
from types import ModuleType

from pytest import mark


def defined_classes(*, module: ModuleType) -> set[str]:
    return {name for name, value in vars(module).items() if isclass(value) and value.__module__ == module.__name__}


def defined_functions(*, module: ModuleType) -> set[str]:
    return {name for name, value in vars(module).items() if isfunction(value) and value.__module__ == module.__name__}


@mark.unit_testing
def test_set_value_object_base_module_defines_only_set_value_object_base_class() -> None:
    module = import_module('value_object_pattern.models.collections._set_value_object_base')

    assert defined_classes(module=module) == {'_SetValueObjectBase'}
    assert defined_functions(module=module) == set()


@mark.unit_testing
def test_dict_value_object_module_defines_only_dict_value_object_class() -> None:
    module = import_module('value_object_pattern.models.collections.dict_value_object')

    assert defined_classes(module=module) == {'DictValueObject'}
    assert defined_functions(module=module) == set()


@mark.unit_testing
def test_frozen_set_value_object_module_defines_only_frozen_set_value_object_class() -> None:
    module = import_module('value_object_pattern.models.collections.frozen_set_value_object')

    assert defined_classes(module=module) == {'FrozenSetValueObject'}
    assert defined_functions(module=module) == set()


@mark.unit_testing
def test_list_value_object_module_defines_only_list_value_object_class() -> None:
    module = import_module('value_object_pattern.models.collections.list_value_object')

    assert defined_classes(module=module) == {'ListValueObject'}
    assert defined_functions(module=module) == set()


@mark.unit_testing
def test_mapping_value_object_module_defines_only_mapping_value_object_class() -> None:
    module = import_module('value_object_pattern.models.collections.mapping_value_object')

    assert defined_classes(module=module) == {'MappingValueObject'}
    assert defined_functions(module=module) == set()


@mark.unit_testing
def test_sequence_value_object_module_defines_only_sequence_value_object_class() -> None:
    module = import_module('value_object_pattern.models.collections.sequence_value_object')

    assert defined_classes(module=module) == {'SequenceValueObject'}
    assert defined_functions(module=module) == set()


@mark.unit_testing
def test_set_value_object_module_defines_only_set_value_object_class() -> None:
    module = import_module('value_object_pattern.models.collections.set_value_object')

    assert defined_classes(module=module) == {'SetValueObject'}
    assert defined_functions(module=module) == set()


@mark.unit_testing
def test_tuple_value_object_module_defines_only_tuple_value_object_class() -> None:
    module = import_module('value_object_pattern.models.collections.tuple_value_object')

    assert defined_classes(module=module) == {'TupleValueObject'}
    assert defined_functions(module=module) == set()


@mark.unit_testing
def test_collection_support_module_defines_functions_without_classes() -> None:
    module = import_module('value_object_pattern.models.collections._collection_support')

    assert defined_classes(module=module) == set()
    assert defined_functions(module=module) == {'format_type_argument', 'is_type_argument'}
