# API Operations Guide

## Health checks

A health endpoint reports whether an API process can respond to requests.
A successful response can use HTTP status code 200 and return a small JSON
object such as `{"status": "ok"}`. Health checks help operators detect whether
a service is available.

## Choosing an HTTP method

Use GET to retrieve information without changing server state. Use POST to
submit data that may create a resource or trigger an operation. A client
should not assume that retrying a POST is safe unless the API defines that
behavior.

## Status codes

Use a 2xx status code for a successful request. Use 4xx codes when the request
cannot be handled because of something about the client request. Use 5xx codes
when the server fails while handling a request. The response body can provide
a short explanation that helps the client recover.

## Error responses

Return errors in a consistent JSON shape. Include a human-readable message
and, when useful, a stable error code. Avoid returning secrets, stack traces,
or internal system details to clients.
