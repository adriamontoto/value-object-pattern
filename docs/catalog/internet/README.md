# Internet Value Objects

Internet value objects validate web, network, protocol, and software-version values. They are useful for accepting structured configuration and user-facing input before the value is used by application code.

## Imports

```python
from value_object_pattern.usables.internet import (
    DomainOrLocalhostValueObject,
    DomainValueObject,
    EmailAddressValueObject,
    HttpMethodValueObject,
    HttpStatusCodeValueObject,
    IpAddressValueObject,
    IpNetworkValueObject,
    MediaTypeValueObject,
    PortValueObject,
    SemanticVersionValueObject,
)
from value_object_pattern.usables.internet.uri import HttpsUrlValueObject, UrlValueObject
```

## URLs, Hosts, And Domains

| Value Object                   | Rule                                                     |
| ------------------------------ | -------------------------------------------------------- |
| `UrlValueObject`               | Validates URL syntax and stores the normalized URL form. |
| `HttpUrlValueObject`           | Accepts only HTTP URLs.                                  |
| `HttpsUrlValueObject`          | Accepts only HTTPS URLs.                                 |
| `HttpHttpsUrlValueObject`      | Accepts HTTP or HTTPS URLs.                              |
| `HostValueObject`              | Accepts host values.                                     |
| `DomainOrLocalhostValueObject` | Accepts domain values or `localhost`.                    |
| `DomainValueObject`            | Validates domain labels and top-level domains.           |

`UrlValueObject`, `HttpUrlValueObject`, `HttpsUrlValueObject`, and `HttpHttpsUrlValueObject` expose the parsed parts of the stored URL through the `scheme`, `netloc`, `path`, `query`, and `fragment` properties. For `https://example.com:8080/a?x=1#top`, they return `https`, `example.com:8080`, `/a`, `x=1`, and `top`. A missing part returns `None`.

## Addresses, Networks, And Ports

| Value Object             | Rule                                   |
| ------------------------ | -------------------------------------- |
| `IpAddressValueObject`   | Accepts IPv4 or IPv6 address values.   |
| `IpNetworkValueObject`   | Accepts IPv4 or IPv6 network values.   |
| `Ipv4AddressValueObject` | Accepts IPv4 address values.           |
| `Ipv6AddressValueObject` | Accepts IPv6 address values.           |
| `Ipv4NetworkValueObject` | Accepts IPv4 network values.           |
| `Ipv6NetworkValueObject` | Accepts IPv6 network values.           |
| `MacAddressValueObject`  | Accepts supported MAC address formats. |
| `PortValueObject`        | Accepts valid TCP/UDP port numbers.    |

Format-specific MAC classes are exported from `value_object_pattern.usables.internet.mac_addresses`.

| Value Object                     | Format              | Example             |
| -------------------------------- | ------------------- | ------------------- |
| `RawMacAddressValueObject`       | 12 hex digits       | `D5B9EB4DC276`      |
| `UniversalMacAddressValueObject` | Colon-separated     | `D5:B9:EB:4D:C2:76` |
| `WindowsMacAddressValueObject`   | Hyphen-separated    | `D5-B9-EB-4D-C2-76` |
| `CiscoMacAddressValueObject`     | Dot-separated quads | `D5B9.EB4D.C276`    |
| `SpaceMacAddressValueObject`     | Space-separated     | `D5 B9 EB 4D C2 76` |

`MacAddressValueObject` accepts any of these formats and stores the raw form. Its `to_raw()`, `to_universal()`, `to_windows()`, `to_cisco()`, and `to_space()` methods return the address in each format. Every MAC value object stores hex digits in uppercase.

Address and network constants are named constructors that take no arguments:

| Value object | Named constructors |
| ------------ | ------------------ |
| `Ipv4AddressValueObject` | `UNSPECIFIED()` (`0.0.0.0`), `LOOPBACK()` (`127.0.0.1`), `BROADCAST()` (`255.255.255.255`) |
| `Ipv6AddressValueObject` | `UNSPECIFIED()` (`::`), `LOOPBACK()` (`::1`) |
| `MacAddressValueObject` | `NULL()` (`000000000000`), `BROADCAST()` (`FFFFFFFFFFFF`) |

`Ipv4AddressValueObject` and `Ipv6AddressValueObject` provide `is_reserved()`, `is_private()`, `is_global()`, `is_multicast()`, `is_unspecified()`, `is_loopback()`, and `is_link_local()`. Each returns a `bool` with the meaning of the matching `ipaddress` property.

`Ipv4NetworkValueObject` provides `get_network()` and `get_broadcast()`, which return an `Ipv4AddressValueObject`, `get_mask()`, which returns the prefix length as an `int`, `get_number_addresses()`, which returns an `int`, and `hosts()` and `all_addresses()`, which yield `Ipv4AddressValueObject` instances. `hosts()` skips the network and broadcast addresses; `all_addresses()` includes them. `Ipv6NetworkValueObject` provides the same methods except `get_broadcast()`, and yields `Ipv6AddressValueObject` instances.

`IpAddressValueObject` provides `is_ipv4_address()` and `is_ipv6_address()`. `IpNetworkValueObject` provides `is_ipv4_network()` and `is_ipv6_network()`. `HostValueObject` provides `is_domain()`, `is_ipv4_address()`, and `is_ipv6_address()`. Each returns a `bool`.

`MacAddressValueObject` and every format-specific MAC class provide `to_raw()`, `to_universal()`, `to_windows()`, `to_cisco()`, and `to_space()`, which return the address as a string in that format.

`PortValueObject` named constructors take no arguments and return the port shown in parentheses: `FTP_DATA` (20), `FTP_CONTROL` (21), `SSH` (22), `TELNET` (23), `SMTP` (25), `DNS` (53), `DHCP_SERVER` (67), `DHCP_CLIENT` (68), `HTTP` (80), `POP3` (110), `NTP` (123), `IMAP` (143), `SNMP_MONITOR` (161), `SNMP_TRAP` (162), `LDAP` (389), `HTTPS` (443), `DoH` (443), `SMTPS` (465), `DoT` (853), `IMAPS` (993), `POP3S` (995), `OPENVPN` (1194), `MICROSOFT_SQL_SERVER` (1433), `ORACLE` (1521), `MYSQL` (3306), `MARIADB` (3306), `RDP` (3389), `POSTGRESQL` (5432), `REDIS` (6379), `MINECRAFT` (25565), `MONGODB` (27017), `WIREGUARD` (51820).

`PortValueObject.system_ports()` returns `(0, 1023)`, `PortValueObject.user_ports()` returns `(1024, 49151)`, and `PortValueObject.ephemeral_ports()` returns `(1024, 65535)`, the range RFC 6056 recommends. Each returns a tuple of two `PortValueObject` instances: the first and last port of the range.

## HTTP Methods And Status Codes

`HttpMethodValueObject` accepts the case-sensitive methods `CONNECT`, `DELETE`, `GET`, `HEAD`, `OPTIONS`, `PATCH`, `POST`, `PUT`, `QUERY`, and `TRACE`. Each method is also available as a named constructor.

`HttpStatusCodeValueObject` accepts integer status codes from `100` through `599`. Named constructors cover known codes, and `.reason_phrase` returns the known phrase or `None` for an unassigned code.

```python
from value_object_pattern.usables.internet import HttpMethodValueObject, HttpStatusCodeValueObject


method = HttpMethodValueObject.GET()
not_found = HttpStatusCodeValueObject.NOT_FOUND()
unassigned = HttpStatusCodeValueObject(value=599)

assert method.value == "GET"
assert not_found.value == 404
assert not_found.reason_phrase == "Not Found"
assert unassigned.reason_phrase is None
```

Each named constructor takes no arguments and returns the status code shown in parentheses, for example `HttpStatusCodeValueObject.OK()` returns `200`.

| Class | Named constructors |
| ----- | ------------------ |
| Informational (1xx) | `CONTINUE` (100), `SWITCHING_PROTOCOLS` (101), `PROCESSING` (102), `EARLY_HINTS` (103), `UPLOAD_RESUMPTION_SUPPORTED` (104) |
| Success (2xx) | `OK` (200), `CREATED` (201), `ACCEPTED` (202), `NON_AUTHORITATIVE_INFORMATION` (203), `NO_CONTENT` (204), `RESET_CONTENT` (205), `PARTIAL_CONTENT` (206), `MULTI_STATUS` (207), `ALREADY_REPORTED` (208), `IM_USED` (226) |
| Redirection (3xx) | `MULTIPLE_CHOICES` (300), `MOVED_PERMANENTLY` (301), `FOUND` (302), `SEE_OTHER` (303), `NOT_MODIFIED` (304), `USE_PROXY` (305), `UNUSED` (306), `TEMPORARY_REDIRECT` (307), `PERMANENT_REDIRECT` (308) |
| Client error (4xx) | `BAD_REQUEST` (400), `UNAUTHORIZED` (401), `PAYMENT_REQUIRED` (402), `FORBIDDEN` (403), `NOT_FOUND` (404), `METHOD_NOT_ALLOWED` (405), `NOT_ACCEPTABLE` (406), `PROXY_AUTHENTICATION_REQUIRED` (407), `REQUEST_TIMEOUT` (408), `CONFLICT` (409), `GONE` (410), `LENGTH_REQUIRED` (411), `PRECONDITION_FAILED` (412), `CONTENT_TOO_LARGE` (413), `URI_TOO_LONG` (414), `UNSUPPORTED_MEDIA_TYPE` (415), `RANGE_NOT_SATISFIABLE` (416), `EXPECTATION_FAILED` (417), `IM_A_TEAPOT` (418), `MISDIRECTED_REQUEST` (421), `UNPROCESSABLE_CONTENT` (422), `LOCKED` (423), `FAILED_DEPENDENCY` (424), `TOO_EARLY` (425), `UPGRADE_REQUIRED` (426), `PRECONDITION_REQUIRED` (428), `TOO_MANY_REQUESTS` (429), `REQUEST_HEADER_FIELDS_TOO_LARGE` (431), `UNAVAILABLE_FOR_LEGAL_REASONS` (451) |
| Server error (5xx) | `INTERNAL_SERVER_ERROR` (500), `NOT_IMPLEMENTED` (501), `BAD_GATEWAY` (502), `SERVICE_UNAVAILABLE` (503), `GATEWAY_TIMEOUT` (504), `HTTP_VERSION_NOT_SUPPORTED` (505), `VARIANT_ALSO_NEGOTIATES` (506), `INSUFFICIENT_STORAGE` (507), `LOOP_DETECTED` (508), `NOT_EXTENDED` (510), `NETWORK_AUTHENTICATION_REQUIRED` (511) |

## Media Types

`MediaTypeValueObject` validates HTTP media-type syntax, normalizes type and subtype casing, and exposes parsed parameters. Named constructors cover common media types:

```python
from value_object_pattern.usables.internet import MediaTypeValueObject


json_type = MediaTypeValueObject.JSON()
plain_text = MediaTypeValueObject.TEXT_PLAIN()
upload = MediaTypeValueObject.MULTIPART_FORM_DATA()
pdf = MediaTypeValueObject.APPLICATION_PDF()

assert json_type.value == 'application/json'
assert plain_text.value == 'text/plain'
assert upload.value == 'multipart/form-data'
assert pdf.value == 'application/pdf'
```

Use direct construction when a parameterized or less common media type is needed:

```python
html = MediaTypeValueObject(value='text/html; charset="UTF-8"')

assert html.top_level_type == 'text'
assert html.subtype == 'html'
assert html.parameters == {'charset': 'UTF-8'}
```

Named constructors take no arguments:

| Named constructor | Value |
| ----------------- | ----- |
| `APPLICATION_OCTET_STREAM()` | `application/octet-stream` |
| `APPLICATION_PDF()` | `application/pdf` |
| `APPLICATION_XML()` | `application/xml` |
| `APPLICATION_ZIP()` | `application/zip` |
| `AUDIO_MPEG()` | `audio/mpeg` |
| `FORM_URLENCODED()` | `application/x-www-form-urlencoded` |
| `IMAGE_GIF()` | `image/gif` |
| `IMAGE_JPEG()` | `image/jpeg` |
| `IMAGE_PNG()` | `image/png` |
| `IMAGE_SVG_XML()` | `image/svg+xml` |
| `MULTIPART_FORM_DATA()` | `multipart/form-data` |
| `JSON()` | `application/json` |
| `TEXT_CSS()` | `text/css` |
| `TEXT_HTML()` | `text/html` |
| `TEXT_JAVASCRIPT()` | `text/javascript` |
| `TEXT_PLAIN()` | `text/plain` |
| `VIDEO_MP4()` | `video/mp4` |

The `top_level_type`, `subtype`, and `parameters` properties return the parsed parts of the stored value.

## Semantic Versions

| Value Object                 | Rule                                                          |
| ---------------------------- | ------------------------------------------------------------- |
| `SemanticVersionValueObject` | Accepts normal semantic versions in `major.minor.patch` form. |

`SemanticVersionValueObject` requires three non-negative ASCII integers without leading zeros. It rejects prefixes, pre-release identifiers, build metadata, and surrounding whitespace. Its `major`, `minor`, and `patch` properties return integers. See [semantic-version increments](../../usage/README.md#work-with-semantic-versions) for methods that create a new version while preserving the original.

## Keys, Slugs, And Metadata

| Value Object                | Rule                                                           |
| --------------------------- | -------------------------------------------------------------- |
| `SnakeCaseKeyValueObject`   | Accepts snake_case key strings.                                |
| `KebabCaseKeyValueObject`   | Accepts kebab-case key strings.                                |
| `SlugValueObject`           | Accepts slug strings.                                          |
| `EmailAddressValueObject`   | Accepts email address strings.                                 |
| `AwsCloudRegionValueObject` | Accepts AWS cloud region identifiers from the package catalog. |
| `UserAgentValueObject`      | Accepts user-agent strings.                                    |

`ImeiValueObject` is available from `value_object_pattern.usables.internet.mobile` for IMEI values.
