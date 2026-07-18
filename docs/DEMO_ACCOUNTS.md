# Judge Demo Accounts

These credentials are deterministic local-test identities. They are not production secrets and must not be reused outside the isolated demo.

| Role | Email | Password |
| --- | --- | --- |
| Small-business owner | `owner@swambok.demo` | `Demo!Owner2026` |
| Partner organization | `partner@swambok.demo` | `Demo!Partner2026` |
| Independent professional | `developer@swambok.demo` | `Demo!Developer2026` |
| Platform administrator | `admin@swambok.demo` | `Demo!Admin2026` |

The login screen provides one-click local access for the owner, independent professional, and administrator when `SWAMBOK_DEMO_MODE=true`.

For the primary demonstration, open `http://127.0.0.1:8092/presentation`, use the business-owner account, and follow `docs/build-week/DEMO_SCRIPT.md`. Presentation mode uses only deterministic fixtures and can be reset repeatedly.
