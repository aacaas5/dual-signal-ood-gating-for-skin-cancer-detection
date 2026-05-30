# Authentication and Authorization

## Implemented state

The repository has no authentication or authorization system.

- No registration, login, logout, password handling/reset, email verification, OAuth, JWT, refresh token, or session flow exists.
- No users, roles, permissions, guards, protected routes, or admin/user distinction exists.
- All five routes are publicly callable.
- Flask receives a hardcoded `SECRET_KEY`, but no code uses sessions or signed cookies.

## Exact request access flow

```text
Anonymous client -> Flask route -> validation/business logic -> response
```

There is no authentication or permission middleware between routing and prediction.

## Security implications

Public access may be intentional for a demo, but expensive unauthenticated inference plus permanent upload storage creates denial-of-service and privacy risk. If the service is exposed beyond a trusted local environment, choose an explicit access model:

1. private research deployment behind organization SSO or reverse-proxy authentication; or
2. public demo with strict rate/size/concurrency limits, private ephemeral storage, abuse monitoring, and no sensitive inputs.

Do not interpret the existing `SECRET_KEY` as evidence of a security boundary.
