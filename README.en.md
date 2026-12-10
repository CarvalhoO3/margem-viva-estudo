# Margem Viva: a product I built end to end

**What it is:** Margem Viva shows Mercado Livre sellers which listings make a profit and which lose money on every sale, and which products drive the store's revenue (ABC analysis). Mercado Livre is the largest online marketplace in Brazil.

**Checked number:** 240 automated tests, all passing (209 for calculations, integrations and screens, plus 31 for the database access rules, run on the Firebase emulator on Dec 10, 2026).

**[Read the case study page (Portuguese)](https://carvalhoo3.github.io/margem-viva-estudo/)** · [Margem Viva website](https://margem-viva.web.app) · [Versão em português](README.md)

![Pricing screen filtered to listings below the target margin: three sample listings have a negative profit per unit](img/precificacao-abaixo-da-margem.webp)

*Screenshot of the app running on my machine (Firebase emulator) with the app's built-in sample data.*

Margem Viva is my own product. The code is private, so this repository shows the architecture, decisions and tests only: no code, no keys, no e-mails, no store data.

## What it does

- **ABC analysis:** products that make up 80% of revenue (A), up to 95% (B) and the rest (C), with Excel export.
- **Listings and pricing:** profit and margin per listing (`profit = price − cost − extras − shipping − fee − tax`) and the price that reaches the target margin.
- Also: promotions with margin, listing alerts, listing quality score, metrics and ads, weekly sales projection, and listing publishing.

| Marketplace | ABC from spreadsheet | Direct store connection | Other screens |
| --- | --- | --- | --- |
| Mercado Livre | Yes | Yes | All |
| Shopee | Yes | Built, not yet tested with a real store | Not yet |
| TikTok Shop | Yes | Built, not yet tested with a real store | Not yet |
| Amazon | Yes | Built, not yet tested with a real store | Not yet |

The Shopee, TikTok Shop and Amazon connections were written from each platform's documentation and can only be checked with a real store after the app is approved.

## How it is built

| Part | Technology |
| --- | --- |
| Front end | JavaScript, HTML, CSS, bundled with esbuild; ExcelJS for exports |
| Login | Firebase Auth (e-mail and password, e-mail verification, password reset) |
| Data and isolation | Firestore with security rules |
| Back end | Cloudflare Worker: verifies the Firebase login, stores tokens, talks to the marketplaces |
| Integration | Mercado Livre API with OAuth and PKCE, read-only by default |

Key decisions:

1. **One function for the ABC math.** Spreadsheets and connected accounts go through the same code; money is summed in cents.
2. **Reports saved in chunks.** A Firestore document holds up to 1 MiB, so rows are stored in chunks of about 600 KB and the main document is written last. The rules reject a report whose chunks are missing.
3. **One failed page, nothing saved.** Orders are fetched page by page; any failure cancels the whole analysis, so a seller never sees half a revenue figure.
4. **Duplicate orders count once,** by order ID; cancelled, returned or unpaid orders are excluded.

## Security and quality

- Store tokens and app secrets live only in collections with no browser read rule; only the Worker reads them, through a service account limited to the database.
- Firestore rules isolate each customer: stores, reports, costs and goals are visible only to the owner and the team.
- OAuth with PKCE, single-use state stored as a hash, and the connection is finished by the same browser and user that started it.
- The Worker checks the login on every call, accepts only the site's origin and limits request size.
- 240 automated tests with `node:test`, jsdom and the Firebase emulator (`@firebase/rules-unit-testing`).

## What I learned

- Access rules are code too, and they need tests.
- A partial result is worse than an error, because it looks right.
- Platform limits shape the design: the 1 MiB document cap led to chunked reports.
- Two tabs can refresh the same token at once, so the refresh got a short lock.

## Next steps

Test the Shopee, TikTok Shop and Amazon connections with real stores once the apps are approved, bring the other screens to those marketplaces, run the tests on every push with GitHub Actions, and measure usage.

---

Luan Carvalho · [portfolio](https://carvalhoo3.github.io/) · [GitHub](https://github.com/CarvalhoO3)
