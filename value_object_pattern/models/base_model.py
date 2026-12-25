"""
Base class for primitive-convertible domain models.
"""

from __future__ import annotations

from sys import version_info

if version_info >= (3, 12):
    from typing import override  # pragma: no cover
else:
    from typing_extensions import override  # pragma: no cover

from abc import ABC, abstractmethod
from copy import deepcopy
from inspect import Parameter, _empty, signature
from keyword import iskeyword
from types import UnionType
from typing import Any, NoReturn, Self, Union, cast, get_args, get_origin, get_type_hints

from ._hashing import make_hashable
from ._secret_redaction import contains_secret_type, redact_error
from .primitive_conversion import from_primitive, to_display_primitive, to_primitive
from .type_matching import matches_expected_type, resolve_type_alias


class BaseModel(ABC):
    """
    Provide representation, equality, copying, and primitive conversion for domain models.

    `BaseModel` is useful for small aggregate-like objects that contain value objects, enums, primitives, collections,
    or nested models. Public and single-underscore attributes participate in equality, hashing, string output, and
    primitive conversion. Double-underscore private attributes are intentionally omitted from those public
    representations.

    ***This class is abstract and should not be instantiated directly***.

    Example:
    ```python
    from datetime import datetime

    from value_object_pattern import BaseModel


    class User(BaseModel):
        name: str
        _birthdate: datetime
        __password: str

        def __init__(self, name: str, birthdate: datetime, password: str) -> None:
            self.name = name
            self.birthdate = birthdate
            self.__password = password


    user = User(name='John Doe', birthdate=datetime.now(), password='password')
    print(user)
    # >>> User(birthdate=1900-01-01T00:00:00+00:00, name=John Doe)
    ```
    """

    @abstractmethod
    def __init__(self) -> None:
        """
        Initialize the BaseModel class.

        ***This method is abstract and should be implemented by the child class***.

        Example:
        ```python
        from datetime import datetime

        from value_object_pattern import BaseModel


        class User(BaseModel):
            name: str
            _birthdate: datetime
            __password: str

            def __init__(self, name: str, birthdate: datetime, password: str) -> None:
                self.name = name
                self.birthdate = birthdate
                self.__password = password


        user = User(name='John Doe', birthdate=datetime.now(), password='password')
        print(user)
        # >>> User(birthdate=1900-01-01T00:00:00+00:00, name=John Doe)
        ```
        """

    @override
    def __repr__(self) -> str:
        """
        Returns the class representation as a string. Private attributes that start with "__" are not included, this
        can be used to hide sensitive information.

        Returns:
            str: String representation of the class.

        Example:
        ```python
        from datetime import datetime

        from value_object_pattern import BaseModel


        class User(BaseModel):
            name: str
            _birthdate: datetime
            __password: str

            def __init__(self, name: str, birthdate: datetime, password: str) -> None:
                self.name = name
                self.birthdate = birthdate
                self.__password = password


        user = User(name='John Doe', birthdate=datetime.now(), password='password')
        print(repr(user))
        # >>> User(birthdate=datetime.datetime(1900, 1, 1, 0, 0), name='John Doe')
        ```
        """
        attributes = []
        for key, value in sorted(self._to_dict(ignore_private=True).items()):
            attributes.append(f'{key}={value!r}')

        return f'{self.__class__.__name__}({", ".join(attributes)})'

    @override
    def __str__(self) -> str:
        """
        Returns the class string representation. Private attributes that start with "__" are not included, this can be
        used to hide sensitive information.

        Returns:
            str: String representation of the class.

        Example:
        ```python
        from datetime import datetime

        from value_object_pattern import BaseModel


        class User(BaseModel):
            name: str
            _birthdate: datetime
            __password: str

            def __init__(self, name: str, birthdate: datetime, password: str) -> None:
                self.name = name
                self.birthdate = birthdate
                self.__password = password


        user = User(name='John Doe', birthdate=datetime.now(), password='password')
        print(str(user))
        # >>> User(birthdate=1900-01-01T00:00:00+00:00, name=John Doe)
        ```
        """
        attributes = []
        for key, value in sorted(self._to_dict(ignore_private=True).items()):
            attributes.append(f'{key}={to_display_primitive(value=value)}')

        return f'{self.__class__.__name__}({", ".join(attributes)})'

    @override
    def __hash__(self) -> int:
        """
        Return a hash of the model state, including nested collection contents.

        Public and single-underscore attributes participate; double-underscore attributes are excluded. List and tuple
        order affects the hash, while mapping and set iteration order does not. A model's hash can change when its
        state changes, so do not mutate it while it is a set member or dictionary key. Hashes can collide and are not
        stable across Python processes.

        Returns:
            int: In-process hash of the model state.

        Raises:
            TypeError: If a traversed collection is cyclic or a contained value is unhashable.

        Example:
        ```python
        from datetime import datetime

        from value_object_pattern import BaseModel


        class User(BaseModel):
            name: str
            _birthdate: datetime
            __password: str

            def __init__(self, name: str, birthdate: datetime, password: str) -> None:
                self.name = name
                self.birthdate = birthdate
                self.__password = password


        user = User(name='John Doe', birthdate=datetime.now(), password='password')
        print(hash(user) == hash(user))
        # >>> True
        ```
        """
        return hash(make_hashable(tuple(sorted(self._to_dict(ignore_private=True).items()))))

    @override
    def __eq__(self, other: object) -> bool:
        """
        Check if the class is equal to another object. Private attributes that start with "__" are not included, this
        can be used to hide sensitive information.

        Args:
            other (object): Object to compare.

        Returns:
            bool: True if the objects are equal, otherwise False.

        Example:
        ```python
        from datetime import datetime

        from value_object_pattern import BaseModel


        class User(BaseModel):
            name: str
            _birthdate: datetime
            __password: str

            def __init__(self, name: str, birthdate: datetime, password: str) -> None:
                self.name = name
                self.birthdate = birthdate
                self.__password = password


        today = datetime.now()
        user = User(name='John Doe', birthdate=today, password='password')
        user_2 = User(name='John Doe', birthdate=today, password='another-password')
        print(user == user_2)
        # >>> True
        ```
        """
        if not isinstance(other, self.__class__):
            return NotImplemented

        return self._to_dict(ignore_private=True) == other._to_dict(ignore_private=True)

    def __copy__(self) -> BaseModel:
        """
        Return a new instance of the same class, with all attributes copied.

        Returns:
            BaseModel: A shallow clone of the instance.

        Example:
        ```python
        from copy import copy

        from value_object_pattern import BaseModel


        class User(BaseModel):
            def __init__(self, tags: list[str]) -> None:
                self.tags = tags


        user = User(tags=['admin'])
        clone = copy(user)

        print(clone is user)
        print(clone.tags is user.tags)
        # >>> False
        # >>> True
        ```
        """
        cls = self.__class__
        clone = cls.__new__(cls)
        for key, value in self.__dict__.items():
            object.__setattr__(clone, key, value)

        return clone

    def __deepcopy__(self, memo: dict[int, Any]) -> BaseModel:
        """
        Return a deep clone, recursively copying the wrapped value.

        Args:
            memo (dict[str, Any]): Dictionary of id's to already copied objects to avoid infinite recursion.

        Returns:
            BaseModel: A deep clone of the instance.

        Example:
        ```python
        from copy import deepcopy

        from value_object_pattern import BaseModel


        class User(BaseModel):
            def __init__(self, tags: list[str]) -> None:
                self.tags = tags


        user = User(tags=['admin'])
        clone = deepcopy(user)

        print(clone is user)
        print(clone.tags is user.tags)
        # >>> False
        # >>> False
        ```
        """
        if id(self) in memo:
            return memo[id(self)]  # type: ignore[ty:unsound-return]

        cls = self.__class__
        clone = cls.__new__(cls)
        memo[id(self)] = clone
        for key, value in self.__dict__.items():
            object.__setattr__(clone, key, deepcopy(value, memo))

        return clone

    def _to_dict(self, *, ignore_private: bool = True) -> dict[str, Any]:
        """
        Returns the class as a dictionary. The difference between this method and `to_primitives` is that this method
        does not convert attributes to primitives.

        ***This method is not intended to be used directly, use `to_primitives` instead.***

        Args:
            ignore_private (bool, optional): Whether to ignore private attributes (those that start with double
            underscore "__"). Defaults to True.

        Returns:
            dict[str, Any]: Dictionary representation of the class.
        """
        dictionary: dict[str, Any] = {}
        for key, value in self.__dict__.items():
            if ignore_private and key.startswith(f'_{self.__class__.__name__}__'):
                continue  # ignore private attributes

            key = key.replace(f'_{self.__class__.__name__}__', '')

            if key.startswith('_'):
                key = key[1:]

            dictionary[key] = value

        return dictionary

    @classmethod
    def from_primitives(cls, primitives: dict[str, Any]) -> Self:
        """
        Create an instance from primitive constructor values.

        Primitive values are converted according to the constructor annotations, including nested `ValueObject`,
        `BaseModel`, `Enum`, collection, union, and type-alias annotations. Union candidates are tried in annotation
        order; choose a concrete type explicitly when conversion depends on another field.

        Args:
            primitives: Dictionary keyed by constructor parameter name.

        Raises:
            TypeError: If the `primitives` is not a dictionary of strings.
            ValueError: If the `primitives` does not have all the required attributes.

        Returns:
            Self: Instance of the class.

        Example:
        ```python
        from datetime import datetime

        from value_object_pattern import BaseModel


        class User(BaseModel):
            name: str
            _birthdate: datetime
            __password: str

            def __init__(self, name: str, birthdate: datetime, password: str) -> None:
                self.name = name
                self.birthdate = birthdate
                self.__password = password


        user = User.from_primitives(primitives={'name': 'John Doe', 'birthdate': datetime.now(), 'password': 'password'})
        print(user.to_primitives())
        # >>> {'name': 'John Doe', 'birthdate': '1900-01-01T00:00:00+00:00'}
        ```
        """  # noqa: E501
        if not isinstance(primitives, dict) or not all(isinstance(key, str) for key in primitives):
            cls._raise_value_is_not_dict_of_strings(value=primitives)

        parameters = cls._get_constructor_parameters()
        primitives = cls._map_keyword_primitives(primitives=primitives, parameters=parameters)
        missing = {name for name, parameter in parameters.items() if parameter.default is _empty and name not in primitives}  # noqa: E501  # fmt: skip
        extra = set(primitives) - parameters.keys()

        if missing or extra:
            cls._raise_value_constructor_parameters_mismatch(primitives=set(primitives), missing=missing, extra=extra)

        constructor_annotations = cls._get_cached_constructor_annotations()
        converted_primitives: dict[str, Any] = {}
        for parameter_name in parameters:
            if parameter_name not in primitives:
                continue

            expected_type = resolve_type_alias(
                constructor_annotations.get(parameter_name, parameters[parameter_name].annotation)
            )
            converted_value = from_primitive(
                value=primitives[parameter_name],
                expected_type=expected_type,
            )
            if get_origin(tp=expected_type) in (Union, UnionType) and not matches_expected_type(
                value=converted_value,
                expected_type=expected_type,
            ):
                try:
                    cls._raise_value_is_not_of_type(
                        parameter=parameter_name,
                        value=converted_value,
                        expected_type=expected_type,
                    )

                except Exception as error:
                    if contains_secret_type(expected_type=expected_type):
                        redact_error(
                            error=error,
                            value=converted_value,
                            subject=f'{cls.__name__} {parameter_name}',
                            visible_names=frozenset({parameter_name}),
                        )

                    raise

            converted_primitives[parameter_name] = converted_value

        return cls(**converted_primitives)

    @staticmethod
    def _map_keyword_primitives(*, primitives: dict[str, Any], parameters: dict[str, Parameter]) -> dict[str, Any]:
        """
        Maps Python keyword primitive keys to their PEP 8 trailing-underscore constructor parameters.

        A key such as `not` cannot be a parameter name, so constructors declare `not_`. The key is mapped only when the
        constructor declares `<keyword>_`, does not declare the bare keyword, and the primitives do not already
        contain `<keyword>_`.

        Args:
            primitives (dict[str, Any]): Primitive values keyed by name.
            parameters (dict[str, Parameter]): Constructor parameters keyed by name.

        Returns:
            dict[str, Any]: Primitives with keyword keys mapped to their constructor parameter names.
        """
        mapped: dict[str, Any] = {}
        for key, value in primitives.items():
            parameter_name = f'{key}_'
            if (
                iskeyword(key)
                and key not in parameters
                and parameter_name in parameters
                and parameter_name not in primitives
            ):
                mapped[parameter_name] = value
                continue

            mapped[key] = value

        return mapped

    @classmethod
    def _get_constructor_parameters(cls) -> dict[str, Parameter]:
        """
        Returns constructor parameters, cached per class while `__init__` is unchanged.

        Returns:
            dict[str, Parameter]: Constructor parameters keyed by name, without `self`.
        """
        constructor = cls.__init__
        cached = cls.__dict__.get('_cached_constructor_parameters')
        if cached is not None and cached[0] is constructor:
            return cast('dict[str, Parameter]', cached[1])

        constructor_signature = signature(obj=constructor)
        parameters: dict[str, Parameter] = {parameter.name: parameter for parameter in constructor_signature.parameters.values() if parameter.name != 'self'}  # noqa: E501  # fmt: skip
        type.__setattr__(cls, '_cached_constructor_parameters', (constructor, parameters))

        return parameters

    @classmethod
    def _get_cached_constructor_annotations(cls) -> dict[str, Any]:
        """
        Returns constructor annotations, cached per class once they resolve while `__init__` is unchanged.

        Annotations that fail to resolve are not cached, so forward references defined later still resolve.

        Returns:
            dict[str, Any]: Mapping from constructor parameter names to annotations.
        """
        constructor = cls.__init__
        cached = cls.__dict__.get('_cached_constructor_annotations')
        if cached is not None and cached[0] is constructor:
            return cast('dict[str, Any]', cached[1])

        annotations = cls._get_constructor_annotations()
        if annotations or not getattr(constructor, '__annotations__', None):
            type.__setattr__(cls, '_cached_constructor_annotations', (constructor, annotations))

        return annotations

    @classmethod
    def _get_constructor_annotations(cls) -> dict[str, Any]:
        """
        Returns resolved constructor annotations when available.

        Returns:
            dict[str, Any]: Mapping from constructor parameter names to annotations.
        """
        try:
            return get_type_hints(cls.__init__)

        except Exception:
            return {}

    @classmethod
    def _raise_value_is_not_of_type(cls, *, parameter: str, value: Any, expected_type: Any) -> NoReturn:
        """
        Raises a TypeError when a primitive cannot be converted to the expected type.

        Args:
            parameter (str): Constructor parameter name.
            value (Any): Converted value.
            expected_type (Any): Expected type annotation.

        Raises:
            TypeError: When value is not of expected type.
        """
        raise TypeError(f'{cls.__name__} parameter <<<{parameter}>>> value <<<{value}>>> must be of type <<<{cls._type_label(type=expected_type)}>>> type. Got <<<{type(value).__name__}>>> type.')  # noqa: E501  # fmt: skip

    @staticmethod
    def _type_label(*, type: Any) -> str:
        """
        Returns a readable label for the given type annotation.

        Args:
            type (Any): Type annotation.

        Returns:
            str: Formatted type label.
        """
        origin = get_origin(tp=type)
        if origin in (Union, UnionType):
            parts = [BaseModel._type_label(type=item) for item in get_args(type)]
            return ' | '.join(parts)

        if type is Any:
            return 'Any'

        if hasattr(type, '__name__'):
            return type.__name__  # type: ignore[ty:unsound-return]

        return str(type).replace('typing.', '')

    @classmethod
    def _raise_value_is_not_dict_of_strings(cls, value: Any) -> NoReturn:
        """
        Raises a TypeError if the value object `value` is not a dictionary of strings.

        Args:
            value (Any): The provided value.

        Raises:
            TypeError: If the `value` is not a dictionary of strings.
        """
        raise TypeError(f'{cls.__name__} primitives <<<{value}>>> must be a dictionary of strings. Got <<<{type(value).__name__}>>> type.')  # noqa: E501  # fmt: skip

    @classmethod
    def _raise_value_constructor_parameters_mismatch(
        cls,
        primitives: set[str],
        missing: set[str],
        extra: set[str],
    ) -> NoReturn:
        """
        Raises a ValueError if the value object constructor parameters do not match the provided primitives.

        Args:
            primitives (set[str]): Set of primitives keys. Only the keys are used to not expose private attributes.
            missing (set[str]): Set of missing parameters.
            extra (set[str]): Set of extra parameters.

        Raises:
            ValueError: If the constructor parameters do not match the provided primitives.
        """
        primitives_names = ', '.join(sorted(primitives))
        missing_names = ', '.join(sorted(missing))
        extra_names = ', '.join(sorted(extra))

        raise ValueError(f'{cls.__name__} primitives <<<{primitives_names}>>> must contain all constructor parameters. Missing parameters: <<<{missing_names}>> and extra parameters: <<<{extra_names}>>>.')  # noqa: E501  # fmt: skip

    def to_primitives(self) -> dict[str, Any]:
        """
        Convert public model state to primitive values.

        Double-underscore private attributes are excluded. Value objects, enums, nested models, and collections are
        converted recursively.

        Returns:
            dict[str, Any]: Primitive dictionary representation of the model.

        Example:
        ```python
        from datetime import datetime

        from value_object_pattern import BaseModel


        class User(BaseModel):
            name: str
            _birthdate: datetime
            __password: str

            def __init__(self, name: str, birthdate: datetime, password: str) -> None:
                self.name = name
                self.birthdate = birthdate
                self.__password = password


        user = User(name='John Doe', birthdate=datetime.now(), password='password')
        print(user.to_primitives())
        # >>> {'name': 'John Doe', 'birthdate': '1900-01-01T00:00:00+00:00'}
        ```
        """
        dictionary = self._to_dict(ignore_private=True)
        for key, value in dictionary.items():
            dictionary[key] = to_primitive(value=value)

        return dictionary
