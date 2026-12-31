# CHANGELOG

<!-- version list -->

## v1.43.0 (2026-12-31)

### 🐛 Bug Fixes

- **models**: Convert dictionaries to parameterized generic models
  ([`e421256`](https://github.com/adriamontoto/value-object-pattern/commit/e4212567df69a77f3664421b041b4362aadd1641))

### 📦 Build System

- Bump ruff from 0.17.6 to 0.17.8 in the uv-minor-patch group
  ([#203](https://github.com/adriamontoto/value-object-pattern/pull/203),
  [`cd46021`](https://github.com/adriamontoto/value-object-pattern/commit/cd46021a2e1b9e90101c886918e96965b46db887))

### 🧹 Chores

- Update content lists ([#204](https://github.com/adriamontoto/value-object-pattern/pull/204),
  [`0437fa1`](https://github.com/adriamontoto/value-object-pattern/commit/0437fa122e3a344cbce9acdc5867ef7880f7a620))

### 🤖 Continuous Integration

- Bump https://github.com/commitizen-tools/commitizen from v4.20.1 to 4.20.5
  ([#202](https://github.com/adriamontoto/value-object-pattern/pull/202),
  [`dbdbd9c`](https://github.com/adriamontoto/value-object-pattern/commit/dbdbd9cff3026de8b38257c8eb5f8bf0af3fa82f))

- Bump the actions-minor-patch group with 4 updates
  ([#201](https://github.com/adriamontoto/value-object-pattern/pull/201),
  [`754eb5f`](https://github.com/adriamontoto/value-object-pattern/commit/754eb5fa31f8951506c4451e23c6c3ede0666b09))

### ✨ Features

- **usables**: Implement MultilinePrintableStringValueObject for handling multiline printable
  strings
  ([`89fcc86`](https://github.com/adriamontoto/value-object-pattern/commit/89fcc86d1f504ac4cb6aa24fed44681d077c8081))

## v1.42.1 (2026-12-26)

### 🐛 Bug Fixes

- **build**: Install only locked dependencies in CI
  ([`06917b9`](https://github.com/adriamontoto/value-object-pattern/commit/06917b972c384e0e61aec3ef489cd3496502f9d6))

- **dependencies**: Update object-mother-pattern to version 3.17.1 and clean up uv.lock
  ([`a319c8d`](https://github.com/adriamontoto/value-object-pattern/commit/a319c8d085b045f74d769978e169567213607299))

- **usables**: Correct validation errors and accept 19-digit Discover cards
  ([`26ab831`](https://github.com/adriamontoto/value-object-pattern/commit/26ab831a9323f44d646d8d180998626d05cb091e))

### 🔨 Refactoring

- **tests**: Simplify non-finite float test values in NumberValueObject tests
  ([`e8cee74`](https://github.com/adriamontoto/value-object-pattern/commit/e8cee748e0e0437740e1e2c725eb13c83f1879b3))

## v1.42.0 (2026-12-25)

### 🐛 Bug Fixes

- **dates**: Reject hour 24 in StringTimeValueObject on every Python version
  ([`bd2db78`](https://github.com/adriamontoto/value-object-pattern/commit/bd2db7866b3a105bf3a601df96a1c06f05608a8b))

- **models**: Compare multi-digit hook orders as numbers
  ([`645c0d8`](https://github.com/adriamontoto/value-object-pattern/commit/645c0d83881212107767d4b2ea1d2d0add06afb5))

- **models**: Mask secrets in construction errors
  ([`248d8d8`](https://github.com/adriamontoto/value-object-pattern/commit/248d8d843f54059f49943eb3c0252e6ed2838e17))

- **models**: Match tuple[()] annotations only against empty tuples
  ([`bfdd07b`](https://github.com/adriamontoto/value-object-pattern/commit/bfdd07b78d7c40b01d4e1a2dc0b85c7c17eb3f10))

- **models**: Replace whole class names when titling validation errors
  ([`8a5e2fe`](https://github.com/adriamontoto/value-object-pattern/commit/8a5e2fea5c462e46536df96fd4a232e933ea1b3e))

- **models**: Support pickle in value objects
  ([`6a254fd`](https://github.com/adriamontoto/value-object-pattern/commit/6a254fde806ac392e7419cf2b3329f39e13ce8b0))

### 📦 Build System

- Bump ty from 0.0.113 to 0.0.115 in the uv-minor-patch group
  ([#197](https://github.com/adriamontoto/value-object-pattern/pull/197),
  [`63a258a`](https://github.com/adriamontoto/value-object-pattern/commit/63a258a78eb7233173e69fcb6f21ff1edc409328))

### 🧹 Chores

- Update content lists ([#200](https://github.com/adriamontoto/value-object-pattern/pull/200),
  [`bfa9cae`](https://github.com/adriamontoto/value-object-pattern/commit/bfa9caeae1d0fda7614ac397bb4fedbeab602923))

### 🤖 Continuous Integration

- Bump the actions-minor-patch group with 2 updates
  ([#199](https://github.com/adriamontoto/value-object-pattern/pull/199),
  [`2dd23a5`](https://github.com/adriamontoto/value-object-pattern/commit/2dd23a5975547dbc2686d377d04e699086fb14e2))

- Bump the actions-minor-patch group with 2 updates
  ([#196](https://github.com/adriamontoto/value-object-pattern/pull/196),
  [`fdc5c9a`](https://github.com/adriamontoto/value-object-pattern/commit/fdc5c9ac975ec1bf2e72251d5010bd97424e23a7))

- Commits do not trigger a release by themselves
  ([`b79af47`](https://github.com/adriamontoto/value-object-pattern/commit/b79af4716643051ad17cc90ac56c9cdca6a241f4))

### 📚 Documentation

- Document classproperty, early processing, collection helpers and Luhn checksum
  ([`7aae8d0`](https://github.com/adriamontoto/value-object-pattern/commit/7aae8d03a6405b6671f765339927275ede546e24))

- Document ISO date parsing and semantic versions
  ([`49e2986`](https://github.com/adriamontoto/value-object-pattern/commit/49e2986521aaa0bb90080eff86eb334191310e4d))

- Document named constructors, helpers and their parameters
  ([`094d40b`](https://github.com/adriamontoto/value-object-pattern/commit/094d40bf77d18337f2b4ac31ceb2ba54443c3d81))

- List MAC address format and Spanish plate value objects
  ([`d9ac9e6`](https://github.com/adriamontoto/value-object-pattern/commit/d9ac9e6049247fbda47569ad0bc83a35bb0c457e))

### ✨ Features

- **collections**: Add NotEmptyCollectionValueObject marker
  ([`8952f66`](https://github.com/adriamontoto/value-object-pattern/commit/8952f66b3d559a56c10f856693f5e8d7c3a8e11f))

- **collections**: Add tuple, set, frozen set, sequence and mapping value objects
  ([`bda372b`](https://github.com/adriamontoto/value-object-pattern/commit/bda372b1673e5789337e050a11cb9ab336fa5fe1))

- **collections**: Add UniqueItemsValueObject marker
  ([`fa8de38`](https://github.com/adriamontoto/value-object-pattern/commit/fa8de38fc63c41e78fba3f21dc8d87be7566bbb4))

- **dates**: Implement CronExpressionValueObject
  ([`c30e795`](https://github.com/adriamontoto/value-object-pattern/commit/c30e7955438db846f15399fb9a13f817181da843))

- **dates**: Implement UtcDatetimeValueObject
  ([`e2185ba`](https://github.com/adriamontoto/value-object-pattern/commit/e2185ba25a2aa759ea28dc9a639b73569962bcd7))

- **models**: Add FallbackValueObject
  ([`f8ee8e3`](https://github.com/adriamontoto/value-object-pattern/commit/f8ee8e3b253a0eb035e70b169f0de97ae9cbdafd))

- **models**: Add LengthValueObject and RangeValueObject markers
  ([`9603513`](https://github.com/adriamontoto/value-object-pattern/commit/9603513abb30bb92e38d6dc16442abde289cdae6))

- **models**: Add ordering operators to naturally ordered value objects
  ([`6955387`](https://github.com/adriamontoto/value-object-pattern/commit/6955387ebb51da9f0f96e3f69c26dd1d2bd3c0d3))

- **strings**: Implement StringRegexValueObject
  ([`db057a6`](https://github.com/adriamontoto/value-object-pattern/commit/db057a6082d69ca4c1d7fb9beace7339b24ce700))

### 🚀 Performance Improvements

- **models**: Speed up value object construction and model conversion
  ([`0acd465`](https://github.com/adriamontoto/value-object-pattern/commit/0acd4656796183effd406d0717626989b3670117))

### 🔨 Refactoring

- **dates**: Align duration variants with integer variant conventions
  ([`464dbf4`](https://github.com/adriamontoto/value-object-pattern/commit/464dbf4360de26c6a1154c8da305b67f26e31f63))

### 🧪 Testing

- Add tests for ulid, bcp47, http method, http status code, semantic version and currency code
  ([`5c85a8e`](https://github.com/adriamontoto/value-object-pattern/commit/5c85a8e8798a2edb532e05f7d34459ecf8ad706b))

- Reach full branch coverage and align remaining tests with the standard
  ([`7a4bfcc`](https://github.com/adriamontoto/value-object-pattern/commit/7a4bfcccd333bd553c81b3b5a7b69605a00ef448))

- Remove docstrings from test modules, functions and helpers
  ([`a40ae39`](https://github.com/adriamontoto/value-object-pattern/commit/a40ae39e2a26281bc55b269583c294b399c5e454))

- **uuid**: Mirror source file names and drop test docstrings
  ([`0d92dd1`](https://github.com/adriamontoto/value-object-pattern/commit/0d92dd135bb4ff12076730cf8b8023bf1a5df0e2))

## v1.41.4 (2026-12-16)

### 🐛 Bug Fixes

- Match collection items and keyword-named parameters in from_primitives
  ([`bf128e1`](https://github.com/adriamontoto/value-object-pattern/commit/bf128e1fd08f7a6a3124e369318aff8985046a3f))

## v1.41.3 (2026-12-07)

### 🐛 Bug Fixes

- Resolve type aliases during primitive conversion
  ([`4a66cc5`](https://github.com/adriamontoto/value-object-pattern/commit/4a66cc516621dd1b0bb0c22e01c967fdcd897211))

### 🤖 Continuous Integration

- Bump actions/download-artifact from 7.0.0 to 8.0.2
  ([#193](https://github.com/adriamontoto/value-object-pattern/pull/193),
  [`fe7f1c0`](https://github.com/adriamontoto/value-object-pattern/commit/fe7f1c08776d97811b09210bfbc6af413392f596))

- Bump actions/setup-python from 6.2.0 to 7.1.0
  ([#194](https://github.com/adriamontoto/value-object-pattern/pull/194),
  [`055a5d6`](https://github.com/adriamontoto/value-object-pattern/commit/055a5d64817b6521f864695c263e1c3cace0571d))

- Bump actions/upload-artifact from 5.0.0 to 7.0.2
  ([#191](https://github.com/adriamontoto/value-object-pattern/pull/191),
  [`65f66f2`](https://github.com/adriamontoto/value-object-pattern/commit/65f66f2b9d8229a11b92dccc9f5d0c299b6670d8))

- Bump https://github.com/commitizen-tools/commitizen from v4.19.4 to 4.20.1
  ([#195](https://github.com/adriamontoto/value-object-pattern/pull/195),
  [`b1af5ff`](https://github.com/adriamontoto/value-object-pattern/commit/b1af5ffb4d2d424efe2976612cfff030b3677726))

- Bump py-cov-action/python-coverage-comment-action from 3.40 to 4.7
  ([#192](https://github.com/adriamontoto/value-object-pattern/pull/192),
  [`39d53cf`](https://github.com/adriamontoto/value-object-pattern/commit/39d53cf3b0360799e496fef191cc496a8297967f))

## v1.41.2 (2026-12-07)

### 🐛 Bug Fixes

- Convert ISO datetime strings during primitive hydration
  ([`e45cc4f`](https://github.com/adriamontoto/value-object-pattern/commit/e45cc4fcc0b5ee705b088b23fcb4ce22740f2428))

### 🤖 Continuous Integration

- Bump the actions-minor-patch group with 4 updates
  ([#190](https://github.com/adriamontoto/value-object-pattern/pull/190),
  [`6295354`](https://github.com/adriamontoto/value-object-pattern/commit/62953545c1f48e0ab2cd6a969759d7d393ce99da))

## v1.41.1 (2026-12-07)

### 🐛 Bug Fixes

- Hash nested collection contents in value objects
  ([`fde4bdb`](https://github.com/adriamontoto/value-object-pattern/commit/fde4bdbcb011584353627d8bfb337fbff439b96e))

- The change fixes the CI lint failure
  ([`2d1ade0`](https://github.com/adriamontoto/value-object-pattern/commit/2d1ade0f38a5fd46b476aaf380a3ee13ddc5e748))

### 📦 Build System

- Bump the uv-minor-patch group across 1 directory with 3 updates
  ([#183](https://github.com/adriamontoto/value-object-pattern/pull/183),
  [`5695551`](https://github.com/adriamontoto/value-object-pattern/commit/5695551b289c05c8978a19cd49cd6022fc185936))

- Exclude current packages
  ([`8474867`](https://github.com/adriamontoto/value-object-pattern/commit/84748678a385ff5be88b9c49a04390efc65d4d4b))

- Update filelock to resolve security vulnerabilities
  ([`44c03a4`](https://github.com/adriamontoto/value-object-pattern/commit/44c03a4d3fb24e497c1502b2b560e9c70e77733a))

### 🧹 Chores

- Update content lists ([#188](https://github.com/adriamontoto/value-object-pattern/pull/188),
  [`54d3bae`](https://github.com/adriamontoto/value-object-pattern/commit/54d3bae258fe499e078458bb3be96735ca0a963e))

- Update content lists ([#186](https://github.com/adriamontoto/value-object-pattern/pull/186),
  [`2de7da5`](https://github.com/adriamontoto/value-object-pattern/commit/2de7da5c026768cff83b52d56cc1350a1a063aeb))

- Update content lists ([#185](https://github.com/adriamontoto/value-object-pattern/pull/185),
  [`d73c8cc`](https://github.com/adriamontoto/value-object-pattern/commit/d73c8cc4de752798e79e82775098a6b1c5c838d1))

### 🤖 Continuous Integration

- Bump https://github.com/commitizen-tools/commitizen from v4.18.1 to 4.19.4
  ([#187](https://github.com/adriamontoto/value-object-pattern/pull/187),
  [`bc1e362`](https://github.com/adriamontoto/value-object-pattern/commit/bc1e362edfef1802b68c7d34fcd1ceb9568c9a39))

- Bump the actions-minor-patch group across 1 directory with 7 updates
  ([#184](https://github.com/adriamontoto/value-object-pattern/pull/184),
  [`6630b6a`](https://github.com/adriamontoto/value-object-pattern/commit/6630b6a408b3e923cd90b4725c1e7e0c5b0a3cd5))

## v1.41.0 (2026-11-07)

### ✨ Features

- Remove python-dateutil dependency
  ([`1b161e6`](https://github.com/adriamontoto/value-object-pattern/commit/1b161e6fb0999c53dc047bb8cd5fb972492198e4))

## v1.40.1 (2026-11-06)

### 🐛 Bug Fixes

- Declare typing-extensions for Python 3.11
  ([`aacc623`](https://github.com/adriamontoto/value-object-pattern/commit/aacc62388f9aa56211256c20596a96292acd3c5c))

### 📦 Build System

- Bump to python3.15
  ([`a7d9168`](https://github.com/adriamontoto/value-object-pattern/commit/a7d9168958562129804d908b1ee1f7a332598a07))

## v1.40.0 (2026-11-05)

### 📦 Build System

- Harden uv execution
  ([`1012c3a`](https://github.com/adriamontoto/value-object-pattern/commit/1012c3af157117c01e856e7e34e651ec24a7d682))

### 🧹 Chores

- Update content lists ([#168](https://github.com/adriamontoto/value-object-pattern/pull/168),
  [`2d2dbc0`](https://github.com/adriamontoto/value-object-pattern/commit/2d2dbc086503d17b76bfbdb2cf316fcf4f40fd88))

### 🤖 Continuous Integration

- Update those commit types that create a new version
  ([`cf108eb`](https://github.com/adriamontoto/value-object-pattern/commit/cf108eb94431cd67e145891609443885751ed193))

### 📚 Documentation

- **ci**: Correct generated changelog release spacing
  ([`59a83cc`](https://github.com/adriamontoto/value-object-pattern/commit/59a83cc4c08a45ee7a5d3d492dd9332b613f3aa5))

### ✨ Features

- Implement semantic version value object
  ([`a0179df`](https://github.com/adriamontoto/value-object-pattern/commit/a0179dfdda811df2ec23bb20af1219b0f19bdad9))

## v1.39.1 (2026-09-26)

### 📦 Build System

- Bump the uv-minor-patch group across 1 directory with 3 updates
  ([#163](https://github.com/adriamontoto/value-object-pattern/pull/163),
  [`38d389a`](https://github.com/adriamontoto/value-object-pattern/commit/38d389a1edfe352dc76caff17225993f443fdbe9))


## v1.39.0 (2026-09-26)

### 📦 Build System

- Bump the uv-minor-patch group with 4 updates
  ([#160](https://github.com/adriamontoto/value-object-pattern/pull/160),
  [`8b4700c`](https://github.com/adriamontoto/value-object-pattern/commit/8b4700cb90f1b9a2c7d4a67d15025ce641a77603))

- Constrain vulnerable releases
  ([`5383e51`](https://github.com/adriamontoto/value-object-pattern/commit/5383e51dd805d23d9e5642f5f82bd36342684152))

### ✨ Features

- Implement bcp47 value object
  ([`5866456`](https://github.com/adriamontoto/value-object-pattern/commit/5866456ade29b63a29dc304d7ea881f20919617b))


## v1.38.0 (2026-08-31)

### ✨ Features

- Implement currency code value object using iso4217 alpha3 codes
  ([`ac1cabe`](https://github.com/adriamontoto/value-object-pattern/commit/ac1cabee8ddcba287634a8e741e00907044f44fa))

## v1.37.0 (2026-08-31)

### ✨ Features

- Implement duration value object
  ([`ffa52e6`](https://github.com/adriamontoto/value-object-pattern/commit/ffa52e6f82ec273f2c981af1fee2cc7966b359d1))

- Implement duration value object and its variations, positive, positive or zero, negative and
  negative or zero durations value objects
  ([`a7c241e`](https://github.com/adriamontoto/value-object-pattern/commit/a7c241e2f48fec9c57df74e181abc869cdce4ece))

- Implement media type value object
  ([`b8b7944`](https://github.com/adriamontoto/value-object-pattern/commit/b8b79445e28cee4069e45b7145c7708fb7ba4a3e))

- Implement time value object
  ([`3487e7d`](https://github.com/adriamontoto/value-object-pattern/commit/3487e7d5e03e461b022264c8069f33c80c780b32))

- Implement ulid identifier
  ([`b891602`](https://github.com/adriamontoto/value-object-pattern/commit/b891602100d3879e6ac8ffb875aada43a87f6430))

## v1.36.0 (2026-08-23)

### ✨ Features

- Implement http method value object
  ([`0b8e828`](https://github.com/adriamontoto/value-object-pattern/commit/0b8e8287840b5034956d85ed7b19cce5c6e4b54d))

- Implement http status code value object
  ([`d7022b2`](https://github.com/adriamontoto/value-object-pattern/commit/d7022b25073a8d9fd6b3ffb49cbf5890d9884dcd))

- Implement number, positive number and positive or zero number value objects
  ([`ec040db`](https://github.com/adriamontoto/value-object-pattern/commit/ec040db6a6794a8d9479621431a091cfe6e25165))

## v1.35.0 (2026-08-18)

### 🐛 Bug Fixes

- Validate Spanish IBAN CCC control digits
  ([`84cd53b`](https://github.com/adriamontoto/value-object-pattern/commit/84cd53b054343dc6c931655a6dcc272cf33e67fb))

- **build**: Target correct Python environments locally and in CI
  ([`ead2138`](https://github.com/adriamontoto/value-object-pattern/commit/ead2138a2ca2fa867eb72a6321150ec820b5d634))

### 📦 Build System

- Add lockfile to project
  ([`564db4e`](https://github.com/adriamontoto/value-object-pattern/commit/564db4e70e565aac119382d15e41d2c86889aa6b))

### ✨ Features

- Implement ip address network value object
  ([`ec33ebe`](https://github.com/adriamontoto/value-object-pattern/commit/ec33ebef5f4e890d0702b87d92d9763f209dfcd1))

### 🚀 Performance Improvements

- Make value objects cache validations and process decorators
  ([`9a8cafc`](https://github.com/adriamontoto/value-object-pattern/commit/9a8cafcf24b95e0f89b4894dc129e75ff80b39b9))

## v1.34.0 (2026-07-18)

### ✨ Features

- Implement Base32, Base36, Base56, Base58, and Hexadecimal string value
  ([`eb0ea76`](https://github.com/adriamontoto/value-object-pattern/commit/eb0ea761e83849a8b6dbe313f367e0386ad58251))

- Implement SecretValueObject as a composition marker for display redaction
  ([`614ae27`](https://github.com/adriamontoto/value-object-pattern/commit/614ae27c9a05a2f9c4c67b6a01f65ef44cb681b1))

## v1.33.1 (2026-07-18)

### 🐛 Bug Fixes

- Delegate URL validation errors to overridable hooks
  ([`e9bbdb4`](https://github.com/adriamontoto/value-object-pattern/commit/e9bbdb4f900e58e45bcbe8d7e96ccd62ac01a7d6))

## v1.33.0 (2026-07-18)

### ✨ Features

- Implement DomainOrLocalhostValueObject
  ([`ad82be3`](https://github.com/adriamontoto/value-object-pattern/commit/ad82be32822fa3169bd99c2e19515edbff1fc198))

## v1.32.0 (2026-07-17)

### ✨ Features

- Implement Base64StringValueObject
  ([`542631b`](https://github.com/adriamontoto/value-object-pattern/commit/542631b25ee6ad333b85ca81fbc9c366fd1b5411))

## v1.31.1 (2026-07-13)

### 🐛 Bug Fixes

- What happens when from_primitives receives a not the expected type
  ([`dcd58cf`](https://github.com/adriamontoto/value-object-pattern/commit/dcd58cf85f47e49a27a233ef7ed70764d1066ba9))

## v1.31.0 (2026-06-20)

### ✨ Features

- Implement inline construction for UnionValueObject, ListValueObject and DictValueObject
  ([`8182691`](https://github.com/adriamontoto/value-object-pattern/commit/8182691af9a16e5cca02f9e318500f550af7a41e))

## v1.30.0 (2026-06-17)

### 🐛 Bug Fixes

- Use importlib.resources to read resource files
  ([`64fc0cd`](https://github.com/adriamontoto/value-object-pattern/commit/64fc0cda8d982cde32091c0b441ee9dc2126dd5c))

### ✨ Features

- Implement value object pattern skill for AI agents
  ([`1dfb2d7`](https://github.com/adriamontoto/value-object-pattern/commit/1dfb2d7164211254f00325ce67f7e02beae66008))

## v1.29.2 (2026-05-21)

### 🐛 Bug Fixes

- Remove parameter anchor from files()
  ([`694c71f`](https://github.com/adriamontoto/value-object-pattern/commit/694c71f25877a089610798e6b7efde9f60c8ed99))

## v1.29.1 (2026-05-20)

### 🐛 Bug Fixes

- Update dependency installation instructions and clean commands in Makefile
  ([`ddfa37b`](https://github.com/adriamontoto/value-object-pattern/commit/ddfa37b1773504413085430d090fa721ff5d53ac))

## v1.29.0 (2026-05-20)

### ✨ Features

- Implement secret string value object with redacted display behavior
  ([`a921396`](https://github.com/adriamontoto/value-object-pattern/commit/a9213967de362294205812a7ab53b06d2e3805f9))

## v1.28.0 (2026-04-29)

### ✨ Features

- Implement PascalCaseStringValueObject for PascalCase validation
  ([`08f79fd`](https://github.com/adriamontoto/value-object-pattern/commit/08f79fd2fe4a1ff06be4c22d4665ebf8f5fa31b3))

## v1.27.0 (2026-04-10)

### ✨ Features

- Implement snake_case, kebab-case, camelCase, and SCREAMING_SNAKE_CASE string value objects
  ([`8b629ef`](https://github.com/adriamontoto/value-object-pattern/commit/8b629ef5c5028a05ca0fc237a494bd0ee0215852))

- Implement user agent value object
  ([`f9d8ef3`](https://github.com/adriamontoto/value-object-pattern/commit/f9d8ef3bfc8f68ac08dfb0b966ebdaa406333921))

## v1.26.0 (2026-02-24)

### 🐛 Bug Fixes

- Move recursive form primitive conversion logic to a dedicated helper function
  ([`cbcca34`](https://github.com/adriamontoto/value-object-pattern/commit/cbcca341c218ac4e68fb7b705abc04406ad4d1a6))

- Move recursive primitive conversion logic to a dedicated helper function
  ([`62bf629`](https://github.com/adriamontoto/value-object-pattern/commit/62bf62961d5400c903a98f0e4b21fea245783192))

### ✨ Features

- Implement UnionValueObject for flexible type handling
  ([`e01c15f`](https://github.com/adriamontoto/value-object-pattern/commit/e01c15feb9c5017205e906878f04dd1816cb881b))

## v1.25.0 (2026-02-17)

### ✨ Features

- Implement KeyValueObject and SlugValueObject implementations
  ([`9304576`](https://github.com/adriamontoto/value-object-pattern/commit/930457684b0e480e2c01775d6cd6b3df6b9af389))

## v1.24.0 (2026-02-17)

### ✨ Features

- Implement from_primitives method to DictValueObject
  ([`bb4301a`](https://github.com/adriamontoto/value-object-pattern/commit/bb4301adb1831ae0740f3b47a5c3b0ffdf0d870d))

## v1.23.0 (2026-02-07)

### ✨ Features

- Implement StrictStringIdentifierValueObject with validation and tests
  ([`1a16507`](https://github.com/adriamontoto/value-object-pattern/commit/1a165079e5f9da5f0be905d143425ee8b7481733))

## v1.22.1 (2025-12-12)

### 🐛 Bug Fixes

- To primitives method not working in dict and list value object
  ([`16dc43b`](https://github.com/adriamontoto/value-object-pattern/commit/16dc43b8c000a6436359a8457bb1a4c39e0469b7))

## v1.22.0 (2025-12-10)

### ✨ Features

- Implement NegativeOrZeroFloatValueObject and PositiveOrZeroFloatValueObject
  ([`297d8d5`](https://github.com/adriamontoto/value-object-pattern/commit/297d8d524ef6b93c61e0e9079293b8a59f89d99f))

## v1.21.0 (2025-12-10)

### 🐛 Bug Fixes

- Update return types to Self in ListValueObject methods
  ([`fa79db2`](https://github.com/adriamontoto/value-object-pattern/commit/fa79db2a3f59c87aea1d43d7f9961c8cc4c89bbf))

### ✨ Features

- Implement NegativeOrZeroIntegerValueObject and PositiveOrZeroIntegerValueObject
  ([`1b03de8`](https://github.com/adriamontoto/value-object-pattern/commit/1b03de848736741758ea552e644a165e9603bb58))

## v1.20.0 (2025-12-10)

### ✨ Features

- Implement DictValueObject
  ([`8509f50`](https://github.com/adriamontoto/value-object-pattern/commit/8509f50d3d63d8f40b16786782f5915c9a9f107f))

## v1.19.0 (2025-12-10)

### ✨ Features

- List value object can handle union types properly
  ([`33ba09a`](https://github.com/adriamontoto/value-object-pattern/commit/33ba09a78d1f933178257e4c9a87a258a438917e))

## v1.18.0 (2025-12-09)

### ✨ Features

- Support python 3.14
  ([`e93c052`](https://github.com/adriamontoto/value-object-pattern/commit/e93c052c0ed2a6b0f7a28d55fbb848eafcfa8b4c))

## v1.17.0 (2025-12-09)

### ✨ Features

- Implement Uuid1ValueObject, Uuid3ValueObject, Uuid5ValueObject, Uuid6ValueObject, Uuid7ValueObject
  Uuid8ValueObject and its tests
  ([`e790a07`](https://github.com/adriamontoto/value-object-pattern/commit/e790a077dd80127c3df8ab99884895e02fff41bf))

## v1.16.0 (2025-11-13)

### 🐛 Bug Fixes

- Update return type hint in from_primitives method to BaseModel for clarity
  ([`abc5ad1`](https://github.com/adriamontoto/value-object-pattern/commit/abc5ad11339345c4be352c9201a69fdf1ba2ce56))

### ✨ Features

- Implement methods for adding, extending, and deleting items in ListValueObject
  ([`8ef1028`](https://github.com/adriamontoto/value-object-pattern/commit/8ef1028b581620c149ba0b5127eab82ea67bcb21))

## v1.15.1 (2025-09-25)

### 🐛 Bug Fixes

- Remove uppercase conversion in StringTimezoneValueObject because timezones are case-sensitive
  ([`d0db365`](https://github.com/adriamontoto/value-object-pattern/commit/d0db365c85732468b68cafcfd488e9c989463d9d))

## v1.15.0 (2025-09-23)

### 🐛 Bug Fixes

- Add type ignore comments for assignment in ListValueObject and EnumerationValueObject classes
  ([`d26ad0c`](https://github.com/adriamontoto/value-object-pattern/commit/d26ad0cb2984aad785b66c126b3ce681e875dbe6))

### ✨ Features

- Implement __copy__ and __deepcopy__ methods in ValueObject and BaseModel
  ([`e5e5af6`](https://github.com/adriamontoto/value-object-pattern/commit/e5e5af6ca46f58b2c17723727180b2871609d0fa))

## v1.14.1 (2025-09-09)

### 🐛 Bug Fixes

- Implement custom type hints to classproperty decorator
  ([`ad93afe`](https://github.com/adriamontoto/value-object-pattern/commit/ad93afee3168ea2c07371fe89639154e9332e10a))

## v1.12.0 (2025-08-25)

### ✨ Features

- Implement type method to ValueObject for retrieving value object primitive type
  ([`8d072cb`](https://github.com/adriamontoto/value-object-pattern/commit/8d072cbc7a4925f1cf47d4ab0cb17a73de32b234))

## v1.11.0 (2025-08-20)

### ✨ Features

- Implement EmailAddressValueObject for validating email addresses
  ([`7282c17`](https://github.com/adriamontoto/value-object-pattern/commit/7282c17c78e8b52c2228ec303e87d42dee98fdbd))

## v1.10.0 (2025-08-20)

### ✨ Features

- Implement IpAddressValueObject that is a mix of IPv4 and IPv6
  ([`e183c6c`](https://github.com/adriamontoto/value-object-pattern/commit/e183c6c7fdc2048506cdced58800168db31a07ac))

## v1.9.0 (2025-08-20)

### ✨ Features

- Implement date and datetime value objects improvement
  ([`97dcdf6`](https://github.com/adriamontoto/value-object-pattern/commit/97dcdf69d774175b33fb47aeffa9a4247ae48d55))

## v1.8.0 (2025-08-11)

### ✨ Features

- **nuss**: Implement province code validation
  ([`721785d`](https://github.com/adriamontoto/value-object-pattern/commit/721785d2569f7bef9cbe1637eb5d1bc1333e909b))

## v1.7.0 (2025-08-11)

### 🐛 Bug Fixes

- Correct file anchor path for provincial plate codes retrieval
  ([`bad5641`](https://github.com/adriamontoto/value-object-pattern/commit/bad564154d098eb99b6fad3b5ef260c6267a7ee1))

### ✨ Features

- Implement validation regex and its methods
  ([`c348745`](https://github.com/adriamontoto/value-object-pattern/commit/c348745b8172d9e2b6db737a04137cf0e4a444f6))

## v1.6.0 (2025-08-07)

### ✨ Features

- Pass processed value to control letter validation methods
  ([`d601c3d`](https://github.com/adriamontoto/value-object-pattern/commit/d601c3d6ed9abcb3901376093f16afd84d7537e8))

- **domain**: Enhance validation methods to utilize processed values and improve error handling
  ([`203434e`](https://github.com/adriamontoto/value-object-pattern/commit/203434ed7a55fa88ea9e46fa89e5281eb0bb30a3))

## v1.5.0 (2025-08-07)

### ✨ Features

- **iban**: Add regex method for accessing identification regex pattern
  ([`543a755`](https://github.com/adriamontoto/value-object-pattern/commit/543a7551044c2cb9c646b1d710e2c4820bd5a492))

## v1.4.0 (2025-08-07)

### ✨ Features

- **internet**: Streamline IPv4 and IPv6 value object implementations for improved validation and
  normalization
  ([`d0dac62`](https://github.com/adriamontoto/value-object-pattern/commit/d0dac62ec610a4c4befb17dee1d67d9c865b82e8))

## v1.3.0 (2025-08-07)

### ✨ Features

- Allow value object to set internal attributes, for better performance
  ([`1828fd0`](https://github.com/adriamontoto/value-object-pattern/commit/1828fd0f32d88e4be2dc155ae1d55577ff1a4a67))

## v1.2.0 (2025-08-07)

### 🐛 Bug Fixes

- Solve linting issues in recently edited files
  ([`266df47`](https://github.com/adriamontoto/value-object-pattern/commit/266df47c5a24e59fbc1acee3ae75ac8fdcdd1d80))

### ✨ Features

- Implement a way to retrieve an early processed value while validating
  ([`bfa8c80`](https://github.com/adriamontoto/value-object-pattern/commit/bfa8c8006115ca15080a706197564187a4e203f0))

- Split mac address value objects into separate value objects for the different formats
  ([`f169022`](https://github.com/adriamontoto/value-object-pattern/commit/f1690220ef7882ed8157075d9649c64223868bd0))

- **internet**: Implement file reading to validate AWS cloud regions
  ([`087809b`](https://github.com/adriamontoto/value-object-pattern/commit/087809bd313aca78ee792f8412ff8108fff1f050))

- **internet**: Implement function to retrieve top level domains from IANA
  ([`06b2403`](https://github.com/adriamontoto/value-object-pattern/commit/06b2403ce1842f15203fa67781387dc0f63560e9))

## v1.1.0 (2025-08-06)

### ✨ Features

- **money**: Implement CreditCardValueObject accepting Visa, Mastercard, Amex and Discovery cards
  ([`e3a5a02`](https://github.com/adriamontoto/value-object-pattern/commit/e3a5a02d30c12b4e52b628250fef7e3df6275556))

## v1.0.0 (2025-08-06)

### ✨ Features

- **identifiers**: Improve importing of identifiers module by making a better hierarchy structure
  ([`490630e`](https://github.com/adriamontoto/value-object-pattern/commit/490630e0aa2aa08e3c4ac7e19c6b779feffabd23))

- **identifiers**: Improve importing of identifiers module by making a better hierarchy structure
  ([`302947e`](https://github.com/adriamontoto/value-object-pattern/commit/302947ea11c3fd35654a898cf92e06500bb84485))

## v0.23.0 (2025-08-06)

### ✨ Features

- **identifiers**: Implement CountryTldValueObject, Iso3166Alpha3CodeValueObject,
  Iso3166NumericCodeValueObject and PhoneCodeValueObject and its conversions
  ([`0129f5b`](https://github.com/adriamontoto/value-object-pattern/commit/0129f5bbe4171c7a1ca60f42a225746acc871016))

## v0.22.0 (2025-08-06)

### 🐛 Bug Fixes

- Change open function to importlib.resources.files because other projects can not access the file
  ([`6ac7be9`](https://github.com/adriamontoto/value-object-pattern/commit/6ac7be9288d9312c971fa31765039001dcd73538))

### ✨ Features

- **identifiers**: Implement NussValueObject
  ([`07cbaf8`](https://github.com/adriamontoto/value-object-pattern/commit/07cbaf831053773b62bf0da599c0b669dc14903d))

## v0.21.0 (2025-08-06)

### ✨ Features

- Implement all spain plate value objects
  ([`f992d1f`](https://github.com/adriamontoto/value-object-pattern/commit/f992d1fed3dfe13762c6eaa3ccb6f13821f148e2))

## v0.20.1 (2025-08-05)

### 🐛 Bug Fixes

- Change open function to importlib.resources.files because other projects can not access the file
  ([`008ea32`](https://github.com/adriamontoto/value-object-pattern/commit/008ea32bbee304813fd22eeee8fc33eb53d9a0ce))

## v0.20.0 (2025-08-05)

### ✨ Features

- **plates**: Implement AgriculturalPlateValueObject
  ([`fd08cea`](https://github.com/adriamontoto/value-object-pattern/commit/fd08cea1db3f3e37ce93d80e6b6886ad9f6a727f))

- **plates**: Implement AirForcePlateValueObject
  ([`b5211a2`](https://github.com/adriamontoto/value-object-pattern/commit/b5211a2c4f87a3ee109a2561fab00296ca8e9ba1))

- **plates**: Implement ArmyPlateValueObject
  ([`b65046d`](https://github.com/adriamontoto/value-object-pattern/commit/b65046d1aa923f8edb8393b4e6ae213dfaacecf3))

- **plates**: Implement CarPlateValueObject that supports variations
  ([`02fe0df`](https://github.com/adriamontoto/value-object-pattern/commit/02fe0df32b4fdd83d528cf5582f2d04159ba6089))

- **plates**: Implement CatalanPolicePlateValueObject
  ([`b5a25aa`](https://github.com/adriamontoto/value-object-pattern/commit/b5a25aadcc8871f80112c5677deeafb310bc08e1))

- **plates**: Implement CivilGuardPlateValueObject
  ([`832e619`](https://github.com/adriamontoto/value-object-pattern/commit/832e6198615d6dc093867ec0b065c3d8aab09ee0))

- **plates**: Implement NationalPolicePlateValueObject
  ([`c792d61`](https://github.com/adriamontoto/value-object-pattern/commit/c792d61cfba65c15da6029db8d7e2caf5dd01fab))

- **plates**: Implement NavyPlateValueObject
  ([`7dac40b`](https://github.com/adriamontoto/value-object-pattern/commit/7dac40b03ad9c48cb58bbe35ffa37efc7502dff2))

- **plates**: Implement OrdinaryPlateValueObject
  ([`8a87d66`](https://github.com/adriamontoto/value-object-pattern/commit/8a87d66f0813355824f5de601baa7606caead8ca))

## v0.19.0 (2025-08-05)

### ✨ Features

- **internet**: Implement ImeiValueObject
  ([`81be1c4`](https://github.com/adriamontoto/value-object-pattern/commit/81be1c4ca0c778d9bb734d85fd46c3ece22cc7e7))

## v0.18.0 (2025-08-05)

### ✨ Features

- **identifiers**: Implement PhoneNumberValueObject
  ([`6945733`](https://github.com/adriamontoto/value-object-pattern/commit/694573329c4429b77066776b437d22cffcda3ed7))

## v0.17.0 (2025-08-04)

### ✨ Features

- **internet**: Implement methods for system, user, and ephemeral port ranges in PortValueObject
  ([`e7c4aaf`](https://github.com/adriamontoto/value-object-pattern/commit/e7c4aaf61b5f3d91366dab5dd53477f381a59f6c))

## v0.16.0 (2025-08-04)

### ✨ Features

- **identifiers**: Implement IbanValueObject
  ([`78ef23d`](https://github.com/adriamontoto/value-object-pattern/commit/78ef23d6851186be6933cf93dd5efff415897fc5))

## v0.15.0 (2025-08-04)

### ✨ Features

- **identifiers**: Implement VinValueObject
  ([`1ec705d`](https://github.com/adriamontoto/value-object-pattern/commit/1ec705de43123372daaa799c821b79cbf35814d0))

## v0.14.0 (2025-08-04)

### ✨ Features

- Implement NifValueObject
  ([`95debb5`](https://github.com/adriamontoto/value-object-pattern/commit/95debb5d9ef814b1f25907392a69644c55bd6dc2))

- **identifiers**: Implement Iso3166Alpha2CodeValueObject
  ([`497316c`](https://github.com/adriamontoto/value-object-pattern/commit/497316cfacb15107a90b8f29f8582a1a804a3923))

## v0.13.0 (2025-08-04)

### ✨ Features

- Implement PassportValueObject
  ([`8896bb6`](https://github.com/adriamontoto/value-object-pattern/commit/8896bb69c265be62ddf756b17f80619ff6ea5bfc))

## v0.12.0 (2025-08-04)

### ✨ Features

- Implement NieValueObject
  ([`d02b3ed`](https://github.com/adriamontoto/value-object-pattern/commit/d02b3ed4960da9210fae9ae1da55d956b86405c4))

## v0.11.0 (2025-08-03)

### ✨ Features

- Implement UuidV4ValueObject and StringUuidV4ValueObject
  ([`9699563`](https://github.com/adriamontoto/value-object-pattern/commit/969956397a0e0233b881aa1e8505cf65542305f9))

## v0.10.0 (2025-07-20)

### 🐛 Bug Fixes

- Update string representation methods to use 'self.value' instead of 'self._value'
  ([`66d6489`](https://github.com/adriamontoto/value-object-pattern/commit/66d648972e67096aec108cfb29931164ddc302e2))

### ✨ Features

- Remove unused collection value objects and introduce ListValueObject
  ([`6483727`](https://github.com/adriamontoto/value-object-pattern/commit/64837273f2828142c934a11016cc758b1b920a9f))

## v0.9.3 (2025-07-05)

### 🐛 Bug Fixes

- Check if the provided primitive parameters are constructor BaseModel parameters
  ([`4908540`](https://github.com/adriamontoto/value-object-pattern/commit/490854067782aea88dbf1c207279ecdac3e047ac))

## v0.9.2 (2025-07-05)

### 🐛 Bug Fixes

- Allow BaseModel and ValueObject or their methods to create primitives dictionary
  ([`71bdec5`](https://github.com/adriamontoto/value-object-pattern/commit/71bdec53f3d057e1263d2e8368f8ba6c283aae57))

## v0.9.1 (2025-07-05)

### 🐛 Bug Fixes

- Raise TypeError if BaseModel.from_primitives parameter is not a dictionary of strings
  ([`b28a112`](https://github.com/adriamontoto/value-object-pattern/commit/b28a112535aebfc8c708981f0e0dcb4d95cab293))

## v0.9.0 (2025-07-03)

### ✨ Features

- Ensure enumeration value object can raise custom exceptions
  ([`888e61e`](https://github.com/adriamontoto/value-object-pattern/commit/888e61e4d5601f754429b26076b721962206fb25))

## v0.8.0 (2025-07-03)

### ✨ Features

- Add support for collections value object
  ([`d7e6acd`](https://github.com/adriamontoto/value-object-pattern/commit/d7e6acd53f1b119dcb72543321c6c895dfddf455))

## v0.7.5 (2025-07-02)

### 🐛 Bug Fixes

- When raising enumeration value object errors add enumeration name
  ([`92f087d`](https://github.com/adriamontoto/value-object-pattern/commit/92f087d84c540d0a3f804b4a65f8f71c7048f6f7))

## v0.7.4 (2025-07-02)

### 🐛 Bug Fixes

- Use enum.value when executing to primitives method
  ([`cbf77fe`](https://github.com/adriamontoto/value-object-pattern/commit/cbf77fe54e9b8d3e79d906ad525bd3ee206e24dd))

## v0.7.3 (2025-07-01)

### 🐛 Bug Fixes

- Make enumeration value object to accept the enumeration and enumeration value, not the key
  ([`7975cee`](https://github.com/adriamontoto/value-object-pattern/commit/7975ceecec5e6cfe726dcf9de7879cbd70728ce8))

## v0.7.2 (2025-06-30)

### 🐛 Bug Fixes

- When the primitive value is an enum convert to the enum key
  ([`8b4316f`](https://github.com/adriamontoto/value-object-pattern/commit/8b4316f158e6d015f279ad183187259f199e215a))

## v0.7.1 (2025-06-28)

### 🐛 Bug Fixes

- Fix DniValueObject tests
  ([`392d785`](https://github.com/adriamontoto/value-object-pattern/commit/392d785b6bda3728f7d07489401326a19de80f14))

- Fix equal method tests
  ([`1ee662b`](https://github.com/adriamontoto/value-object-pattern/commit/1ee662b5b194cdd26b3589fe5db77ff71073cc67))

## v0.7.0 (2025-06-28)

### 🐛 Bug Fixes

- Remove bytes string conversion
  ([`8520732`](https://github.com/adriamontoto/value-object-pattern/commit/8520732319ba8e3702312ec8af3d8ec2bf00c091))

### ✨ Features

- Implement base model
  ([`77b6316`](https://github.com/adriamontoto/value-object-pattern/commit/77b6316a8f3eb4d3937a24c96672ef680a86d844))

## v0.6.2 (2025-06-22)

### 🐛 Bug Fixes

- Change the way enumeration type is tested
  ([`9b400cf`](https://github.com/adriamontoto/value-object-pattern/commit/9b400cfc15719e70393eeccbd921daf1e463a8bb))

## v0.6.1 (2025-06-22)

### 📦 Build System

- Bmp object mother pattern package v3.0.0
  ([`ab8ef08`](https://github.com/adriamontoto/value-object-pattern/commit/ab8ef0841bf7c1217bcf827adfa7e0e7126da8ef))

## v0.6.0 (2025-06-21)

### ✨ Features

- Implement none and not none value object
  ([`56df6be`](https://github.com/adriamontoto/value-object-pattern/commit/56df6be41b18b5d5bf79237ab8e0ac30fcd65de2))

## v0.5.0 (2025-06-21)

### ✨ Features

- Implement timezone value object
  ([`0f8cf72`](https://github.com/adriamontoto/value-object-pattern/commit/0f8cf72f096aa681e269854ad65384de0ace2f12))

## v0.4.0 (2025-06-21)

### 🐛 Bug Fixes

- Discard generic warning
  ([`733a126`](https://github.com/adriamontoto/value-object-pattern/commit/733a1262ebdec453862f7f330256eab6e7386ecc))

### ✨ Features

- Implement parameter attribute to change exception text
  ([`93fe71b`](https://github.com/adriamontoto/value-object-pattern/commit/93fe71bb1946ea2b1917f14506d9ad7c27c55fbf))

## v0.3.0 (2025-06-15)

### ✨ Features

- Implement enumeration value object
  ([`cf2b52e`](https://github.com/adriamontoto/value-object-pattern/commit/cf2b52ef9b42efddb9d7c18c27886a1554d339ad))

## v0.2.0 (2025-06-14)

### ✨ Features

- **identifiers**: Implement a function to raise exceptions
  ([`3656cec`](https://github.com/adriamontoto/value-object-pattern/commit/3656cecc1432a494e3629f00308398bdf3a74e6c))

- **primitives**: Implement a function to raise exceptions
  ([`ade1a0b`](https://github.com/adriamontoto/value-object-pattern/commit/ade1a0b151f491b2133f50047a66fe3eb46a873d))

## v0.1.0 (2025-06-13)

### 🐛 Bug Fixes

- Conditionally import 'override' based on Python version
  ([`90cace2`](https://github.com/adriamontoto/value-object-pattern/commit/90cace272f18e31071457c45714dcfa2a8d9e742))

- Correct method call to use instance reference for IPv6 address validation
  ([`f09c464`](https://github.com/adriamontoto/value-object-pattern/commit/f09c4641cfebade033780f6c8b43674b01ff906b))

- Ensure AWS cloud region codes are case-insensitive in validation
  ([`e6407bc`](https://github.com/adriamontoto/value-object-pattern/commit/e6407bc6ad35d7bc990c2c3aa82739b86a1cac23))

- Handle IPv6 address brackets in validation
  ([`6c88275`](https://github.com/adriamontoto/value-object-pattern/commit/6c88275c2fdd4f9c9fd66061b912d32d82550efa))

- Ignore docstring hardcoded secrets
  ([`ba6f172`](https://github.com/adriamontoto/value-object-pattern/commit/ba6f17271382a0ec6e2fd91f3de36b12abb462ec))

- Ignore security warning because there is no risk
  ([`bc1b358`](https://github.com/adriamontoto/value-object-pattern/commit/bc1b358314f17edc6d3251be4d23e9edb87a747c))

- Move get top layer domains outside DomainValueObject so there is no data leaking
  ([`2575744`](https://github.com/adriamontoto/value-object-pattern/commit/2575744b7f0324dcf98cd2ffab6f78f3b58497f2))

- Remove unused imports
  ([`df92952`](https://github.com/adriamontoto/value-object-pattern/commit/df9295270aa18f56e273f05fb135467afad106f9))

- Update aws cloud region value object regions url
  ([`7a7998a`](https://github.com/adriamontoto/value-object-pattern/commit/7a7998a9f655e8ad4a13d95ada2049e5836f7c26))

- Update import for override based on Python version
  ([`b0f11b8`](https://github.com/adriamontoto/value-object-pattern/commit/b0f11b8fcd953da73906713426289581ab6d28a1))

- Valueobject validation and process were not following the designed order
  ([`ae66553`](https://github.com/adriamontoto/value-object-pattern/commit/ae665532136cc8abba33b2548cee9ab46e3bef2b))

### 📦 Build System

- Remove requirements file and add dependencies to pyproject
  ([`34d37cb`](https://github.com/adriamontoto/value-object-pattern/commit/34d37cbf2380f9791f306fbbe761083e69d568ab))

- Remove tests from builded package
  ([`2043eee`](https://github.com/adriamontoto/value-object-pattern/commit/2043eee4589e03540b0d25356d08d9f3c870015d))

- Update object-mother-pattern version to 2025.1.12 in dependencies
  ([`88ba639`](https://github.com/adriamontoto/value-object-pattern/commit/88ba639128a9e65c0dca2104353cc13f43c27bdc))

### ✨ Features

- Enhance validation decorators with order handling
  ([`f799710`](https://github.com/adriamontoto/value-object-pattern/commit/f799710d79db6172895440588e67d9ae71e1cfa6))

- First commit
  ([`61f3057`](https://github.com/adriamontoto/value-object-pattern/commit/61f3057a3ed59fef7501f6735d1e2ff17a4fd818))

- Implement AwsCloudRegionValueObject for AWS region validation
  ([`46dd9fe`](https://github.com/adriamontoto/value-object-pattern/commit/46dd9fe1c2a6f6b30efde8ba5efd51bf843a2bee))

- Implement Base16, Base32, Base56, Base58, and Base64 value objects for string validation
  ([`40a15d3`](https://github.com/adriamontoto/value-object-pattern/commit/40a15d38d0cc10d7d2c2b7650187dbf67bdea893))

- Implement DateValueObject and DatetimeValueObject for date management
  ([`688a6d5`](https://github.com/adriamontoto/value-object-pattern/commit/688a6d5595cf46dffbbb5395b56e54ad58122ab8))

- Implement DniValueObject for validating Spanish DNI format
  ([`f41c857`](https://github.com/adriamontoto/value-object-pattern/commit/f41c85771e795a466767ea86a7461d779cf1d17c))

- Implement DomainValueObject for domain name validation
  ([`6bb940c`](https://github.com/adriamontoto/value-object-pattern/commit/6bb940cb2d0ef901ddf016108bc9e38780e9024e))

- Implement HexadecimalStringValueObject for validating hexadecimal strings
  ([`3ba70d5`](https://github.com/adriamontoto/value-object-pattern/commit/3ba70d5a2f7c2e8255b3d3fb06d737d09314e519))

- Implement HostValueObject for host validation
  ([`26f4923`](https://github.com/adriamontoto/value-object-pattern/commit/26f49232b6810e3102867d325baf021d94c716fb))

- Implement HttpUrlValueObject, HttpsUrlValueObject, and HttpHttpsUrlValueObject for enhanced URL
  validation
  ([`7375c1f`](https://github.com/adriamontoto/value-object-pattern/commit/7375c1fe8ce69cc88d212890a1b30cd4872d77b7))

- Implement Ipv4AddressValueObject for managing IPv4 addresses
  ([`11b6674`](https://github.com/adriamontoto/value-object-pattern/commit/11b66740c6f3ec1ebf5939fba8f176712d2010b1))

- Implement Ipv4NetworkValueObject for managing IPv4 networks
  ([`c2ec2d3`](https://github.com/adriamontoto/value-object-pattern/commit/c2ec2d35e1e5aea12d9cebbb366e5ec84092cd40))

- Implement Ipv6AddressValueObject for managing IPv6 addresses
  ([`3a256c4`](https://github.com/adriamontoto/value-object-pattern/commit/3a256c4b272abc00382d995421ff6e2d4d6910f9))

- Implement Ipv6NetworkValueObject for managing IPv6 networks
  ([`6f9a73c`](https://github.com/adriamontoto/value-object-pattern/commit/6f9a73ce6d851a97f76c7c3377c96d3de179739b))

- Implement MacAddressValueObject for managing MAC addresses
  ([`f10fc2a`](https://github.com/adriamontoto/value-object-pattern/commit/f10fc2ace39ef955d4a3ffd3329e3648a13a07cc))

- Implement PortValueObject for managing network port
  ([`f036725`](https://github.com/adriamontoto/value-object-pattern/commit/f03672587464f4db07ec8c19b08fca4a20f26891))

- Implement post-validation processing to ValueObject
  ([`02315ae`](https://github.com/adriamontoto/value-object-pattern/commit/02315aecdd0313887587a28a98b9d415a6c4c99d))

- Implement process decorator and refactor value object processing methods
  ([`ceaadee`](https://github.com/adriamontoto/value-object-pattern/commit/ceaadeead02375775ed74d74b6466fa2a36c0440))

- Implement StringUuidValueObject and UuidValueObject for UUID management
  ([`67e13a8`](https://github.com/adriamontoto/value-object-pattern/commit/67e13a89d297a9ea5d41443fd0ce0fb3b7403ed5))

- Implement title attribute in value object model
  ([`b335943`](https://github.com/adriamontoto/value-object-pattern/commit/b33594303997c2f4283296a0f7f8887a66cbb13a))

- Implement unit tests for value object eq, hash, str, repr methods
  ([`e9b4f94`](https://github.com/adriamontoto/value-object-pattern/commit/e9b4f944637a15eb79055ae9f32aa11428645864))

- Implement UrlValueObject for URL handling and validation
  ([`ad6a7d9`](https://github.com/adriamontoto/value-object-pattern/commit/ad6a7d9e89fbb7d7e84d8d6588169989a37d7fa8))

- Implement usage examples to value object classes
  ([`8cdd307`](https://github.com/adriamontoto/value-object-pattern/commit/8cdd3074df5378d1e053a4ae2ab2fab85812da31))

- Implement validation decorator and refactor value object validation methods
  ([`5501b47`](https://github.com/adriamontoto/value-object-pattern/commit/5501b47e946cde87967abb6cb3e91b67674e1004))

- Implement validation method in value object class
  ([`976b022`](https://github.com/adriamontoto/value-object-pattern/commit/976b0226acfbb95632c262e430cecfd724caca64))

- Implement value object implementations for primitive types (string, bytes, boolean, float,
  integer)
  ([`104714e`](https://github.com/adriamontoto/value-object-pattern/commit/104714e0d457e3d455d661fc15115b5118cd8e35))

- Implement value object simple class and its unit tests
  ([`64ba018`](https://github.com/adriamontoto/value-object-pattern/commit/64ba018627dba67a34ce89f2bb8869cf02bae7d9))

- Implement value objects for AWS, resend, openai and github
  ([`7448881`](https://github.com/adriamontoto/value-object-pattern/commit/7448881645cadfdc3a401268164529b215eef78e))

- Remove unused value objects and its tests
  ([`4d90b80`](https://github.com/adriamontoto/value-object-pattern/commit/4d90b8008879f8c929e492b7ede480f2e7cc4581))
