from re import escape

from object_mother_pattern.mothers.internet import AwsCloudRegionMother
from pytest import mark, raises as assert_raises

from value_object_pattern.usables.internet import AwsCloudRegionValueObject


@mark.unit_testing
def test_aws_cloud_region_value_object_happy_path() -> None:
    region = AwsCloudRegionValueObject(value='US-EAST-1')

    assert type(region.value) is str
    assert region.value == 'us-east-1'


@mark.unit_testing
def test_aws_cloud_region_value_object_invalid_value() -> None:
    value = AwsCloudRegionMother.invalid_value()

    with assert_raises(
        expected_exception=ValueError,
        match=escape(f'AwsCloudRegionValueObject value <<<{value}>>> is not a valid AWS cloud region.'),
    ):
        AwsCloudRegionValueObject(value=value)


@mark.unit_testing
def test_aws_cloud_region_value_object_unknown_region() -> None:
    with assert_raises(
        expected_exception=ValueError,
        match=r'AwsCloudRegionValueObject value <<<moon-west-1>>> is not a valid AWS cloud region.',
    ):
        AwsCloudRegionValueObject(value='moon-west-1')


@mark.unit_testing
def test_aws_cloud_region_value_object_accepts_generated_value() -> None:
    generated_value = AwsCloudRegionMother.create()

    assert AwsCloudRegionValueObject(value=generated_value).value == generated_value
