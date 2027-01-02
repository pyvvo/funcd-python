# Changelog

## [0.34.0](https://github.com/pyvvo/funcd-python/compare/v0.33.0...v0.34.0) (2027-01-02)


### Features

* **shim:** ctx.workflow.items reads the items of a step with forEach ([#152](https://github.com/pyvvo/funcd-python/issues/152)) ([f26ed3c](https://github.com/pyvvo/funcd-python/commit/f26ed3c8e8e55d0a6d024887bfc7018b75400229))

## [0.33.0](https://github.com/pyvvo/funcd-python/compare/v0.32.0...v0.33.0) (2027-01-02)


### Features

* **shim:** ctx.workflow starts, checks, reads and cancels a run, and ctx.job.cancel cancels one ([#150](https://github.com/pyvvo/funcd-python/issues/150)) ([9a079aa](https://github.com/pyvvo/funcd-python/commit/9a079aa367e9388c8abb9c97addbd417daedb006))

## [0.32.0](https://github.com/pyvvo/funcd-python/compare/v0.31.0...v0.32.0) (2026-12-27)


### Features

* **shim:** context.secret reads one named Secret, and secret-writer writes a Store ([#148](https://github.com/pyvvo/funcd-python/issues/148)) ([e42c359](https://github.com/pyvvo/funcd-python/commit/e42c35991499d1da54bec76eac5d0e80ca2994d0))

## [0.31.0](https://github.com/pyvvo/funcd-python/compare/v0.30.0...v0.31.0) (2026-11-24)


### Features

* **shim:** a worker in a container reaches the local API at FUNCD_INVOKE_URL with its token, and FUNCD_LOG_STDOUT prints its records ([#144](https://github.com/pyvvo/funcd-python/issues/144)) ([1a35d2f](https://github.com/pyvvo/funcd-python/commit/1a35d2f7f27e0411fe06c013500689060b994b93))

## [0.30.0](https://github.com/pyvvo/funcd-python/compare/v0.29.0...v0.30.0) (2026-11-24)


### Features

* **shim:** a Job's preview call, context.approval and context.job (funcd ADR-0348, ADR-0349) ([#142](https://github.com/pyvvo/funcd-python/issues/142)) ([04977f9](https://github.com/pyvvo/funcd-python/commit/04977f92319a4372121225aa0821659994cbdd08))

## [0.29.0](https://github.com/pyvvo/funcd-python/compare/v0.28.0...v0.29.0) (2026-11-24)


### Features

* **examples:** job-report, a Job whose runs each report on one month (funcd ADR-0347) ([#140](https://github.com/pyvvo/funcd-python/issues/140)) ([17edccb](https://github.com/pyvvo/funcd-python/commit/17edccb5927985dda6c64849cd8c864bc4faf5fb))

## [0.28.0](https://github.com/pyvvo/funcd-python/compare/v0.27.0...v0.28.0) (2026-11-23)


### ⚠ BREAKING CHANGES

* **examples:** every owner names its kind (funcd ADR-0351) ([#137](https://github.com/pyvvo/funcd-python/issues/137))

### Features

* **examples:** every owner names its kind (funcd ADR-0351) ([#137](https://github.com/pyvvo/funcd-python/issues/137)) ([92c995a](https://github.com/pyvvo/funcd-python/commit/92c995a6df3526a3f794bcd8cdc49d7d6ad72b93))

## [0.27.0](https://github.com/pyvvo/funcd-python/compare/v0.26.0...v0.27.0) (2026-11-23)


### Features

* **shim:** a Job's handler gets its run in context.run (funcd ADR-0347) ([#135](https://github.com/pyvvo/funcd-python/issues/135)) ([4f4d2a5](https://github.com/pyvvo/funcd-python/commit/4f4d2a522b6330f8334b5fcbc231f7bcb85721ea))

## [0.26.0](https://github.com/pyvvo/funcd-python/compare/v0.25.0...v0.26.0) (2026-11-22)


### Features

* **shim:** context.addon.fetch calls a bound add-on object's engine through funcd (funcd ADR-0338) ([#133](https://github.com/pyvvo/funcd-python/issues/133)) ([64c88ed](https://github.com/pyvvo/funcd-python/commit/64c88ed4c274309991aad7fa8cef8260a33023df))

## [0.25.0](https://github.com/pyvvo/funcd-python/compare/v0.24.0...v0.25.0) (2026-11-19)


### Features

* **shim:** context.principal says who signed in (funcd ADR-0335) ([#131](https://github.com/pyvvo/funcd-python/issues/131)) ([42f1578](https://github.com/pyvvo/funcd-python/commit/42f157827f30b5946e09db1fb5eafba6a757f00e))

## [0.24.0](https://github.com/pyvvo/funcd-python/compare/v0.23.0...v0.24.0) (2026-11-14)


### Features

* **examples:** secret-writer, a Secret's owner and a writer role write its key through context.secret ([15d2674](https://github.com/pyvvo/funcd-python/commit/15d267490699995c4bc2231cc76de128cba78c59))
* **shim:** api.json describes every ctx client and its methods for funcd's guide, with no ADR numbers ([15d2674](https://github.com/pyvvo/funcd-python/commit/15d267490699995c4bc2231cc76de128cba78c59))

## [0.23.0](https://github.com/pyvvo/funcd-python/compare/v0.22.0...v0.23.0) (2026-11-13)


### Features

* **shim:** ctx.secret.put and delete write one key of a bound Secret ([#127](https://github.com/pyvvo/funcd-python/issues/127)) ([9ce6a55](https://github.com/pyvvo/funcd-python/commit/9ce6a55335b5a443544cddf4c6dca26c65ee19b5))

## [0.22.0](https://github.com/pyvvo/funcd-python/compare/v0.21.0...v0.22.0) (2026-11-13)


### Features

* **examples:** the KV examples mark the regions that funcd's guide includes ([#124](https://github.com/pyvvo/funcd-python/issues/124)) ([8b23da9](https://github.com/pyvvo/funcd-python/commit/8b23da994cd2e42e79481a6c96716b644cb85b63))

## [0.21.0](https://github.com/pyvvo/funcd-python/compare/v0.20.0...v0.21.0) (2026-11-13)


### Features

* **shim:** api.json describes each ctx client's methods for funcd's guide ([#122](https://github.com/pyvvo/funcd-python/issues/122)) ([e17144d](https://github.com/pyvvo/funcd-python/commit/e17144d26b73efcc90420a63b0cf43b079e7beb5))

## [0.20.0](https://github.com/pyvvo/funcd-python/compare/v0.19.3...v0.20.0) (2026-11-09)


### Features

* **shim:** context.kv writes that hold only while a condition holds, and keys that expire ([#120](https://github.com/pyvvo/funcd-python/issues/120)) ([6ad9541](https://github.com/pyvvo/funcd-python/commit/6ad9541b2be9ac53ac6337d42a718f33a465a1dc))

## [0.19.3](https://github.com/pyvvo/funcd-python/compare/v0.19.2...v0.19.3) (2026-11-05)


### Bug Fixes

* **shim:** a head past http.client's limits answers 431 again, and funcd's listener alone checks a head's form ([#118](https://github.com/pyvvo/funcd-python/issues/118)) ([b34ae82](https://github.com/pyvvo/funcd-python/commit/b34ae82e028a6c7af13b3904e953500566444ec2))

## [0.19.2](https://github.com/pyvvo/funcd-python/compare/v0.19.1...v0.19.2) (2026-11-05)


### Bug Fixes

* **shim:** a request whose header block Node's parser would refuse answers 400 and closes ([#116](https://github.com/pyvvo/funcd-python/issues/116)) ([5167905](https://github.com/pyvvo/funcd-python/commit/51679052fcccde3c8a50c595d5b3c8b5614729db))

## [0.19.1](https://github.com/pyvvo/funcd-python/compare/v0.19.0...v0.19.1) (2026-11-05)


### Bug Fixes

* **shim:** a request's body is read before it is answered, chunked too ([#114](https://github.com/pyvvo/funcd-python/issues/114)) ([641d973](https://github.com/pyvvo/funcd-python/commit/641d973fa88196899f73c33d5542e7d00e7ca1be))

## [0.19.0](https://github.com/pyvvo/funcd-python/compare/v0.18.1...v0.19.0) (2026-10-30)


### ⚠ BREAKING CHANGES

* **shim:** the shim checks no contract, since funcd checks every call (funcd ADR-0303) ([#111](https://github.com/pyvvo/funcd-python/issues/111))

### Features

* **shim:** the shim checks no contract, since funcd checks every call (funcd ADR-0303) ([#111](https://github.com/pyvvo/funcd-python/issues/111)) ([2ef3bd0](https://github.com/pyvvo/funcd-python/commit/2ef3bd0a89c2c8d856ed7940a0dd065bd02f0b69))

## [0.18.1](https://github.com/pyvvo/funcd-python/compare/v0.18.0...v0.18.1) (2026-10-30)


### Bug Fixes

* **shim:** warm calls no longer wait for the client's delayed ACK ([#109](https://github.com/pyvvo/funcd-python/issues/109)) ([974fad1](https://github.com/pyvvo/funcd-python/commit/974fad16ba0c1112b0b903fb13bfccad554b6e56))

## [0.18.0](https://github.com/pyvvo/funcd-python/compare/v0.17.0...v0.18.0) (2026-10-27)


### ⚠ BREAKING CHANGES

* **examples:** per-item caps move into a store's quota block (funcd ADR-0292) ([#106](https://github.com/pyvvo/funcd-python/issues/106))

### Features

* **examples:** per-item caps move into a store's quota block (funcd ADR-0292) ([#106](https://github.com/pyvvo/funcd-python/issues/106)) ([033141c](https://github.com/pyvvo/funcd-python/commit/033141c7b1a96d2965309173cc643f8a2e3a0282))

## [0.17.0](https://github.com/pyvvo/funcd-python/compare/v0.16.0...v0.17.0) (2026-10-24)


### ⚠ BREAKING CHANGES

* **examples:** a Bucket prefix's owner names its kind (funcd ADR-0275) ([#104](https://github.com/pyvvo/funcd-python/issues/104))

### Features

* **examples:** a Bucket prefix's owner names its kind (funcd ADR-0275) ([#104](https://github.com/pyvvo/funcd-python/issues/104)) ([e4b71d9](https://github.com/pyvvo/funcd-python/commit/e4b71d91439cc025ed222b9476b08c4f3c9cf880))

## [0.16.0](https://github.com/pyvvo/funcd-python/compare/v0.15.0...v0.16.0) (2026-10-22)


### Features

* **examples:** the Lake examples run duckdb 2.0 (funcd ADR-0262) ([#100](https://github.com/pyvvo/funcd-python/issues/100)) ([e9976a0](https://github.com/pyvvo/funcd-python/commit/e9976a01ba98db6bbe7d022a9297b5e7c3ef9c78))

## [0.15.0](https://github.com/pyvvo/funcd-python/compare/v0.14.0...v0.15.0) (2026-10-22)


### ⚠ BREAKING CHANGES

* **shim:** context.lake replaces context.catalog, and the examples deploy a Lake (funcd ADR-0261) ([#98](https://github.com/pyvvo/funcd-python/issues/98))

### Features

* **shim:** context.lake replaces context.catalog, and the examples deploy a Lake (funcd ADR-0261) ([#98](https://github.com/pyvvo/funcd-python/issues/98)) ([6d0b7ac](https://github.com/pyvvo/funcd-python/commit/6d0b7ac20576f6b247554213d50f9edca2cbce52))

## [0.14.0](https://github.com/pyvvo/funcd-python/compare/v0.13.0...v0.14.0) (2026-10-19)


### ⚠ BREAKING CHANGES

* **examples:** CatalogServices and the sql-readings Workflow declare their stores at their root (funcd ADR-0251, ADR-0250) ([#94](https://github.com/pyvvo/funcd-python/issues/94))
* contract files in place of funcdctl.yaml (funcd ADR-0247) ([#92](https://github.com/pyvvo/funcd-python/issues/92))
* **shim:** context.secret reads each secret from funcd's local API (funcd ADR-0249) ([#95](https://github.com/pyvvo/funcd-python/issues/95))

### Features

* contract files in place of funcdctl.yaml (funcd ADR-0247) ([#92](https://github.com/pyvvo/funcd-python/issues/92)) ([b47d0ed](https://github.com/pyvvo/funcd-python/commit/b47d0ed41d919eb35acab8fb7e7907f4d6513f1d))
* **examples:** CatalogServices and the sql-readings Workflow declare their stores at their root (funcd ADR-0251, ADR-0250) ([#94](https://github.com/pyvvo/funcd-python/issues/94)) ([2b033b2](https://github.com/pyvvo/funcd-python/commit/2b033b2ffc25be23c57a90a9f277488a70d701cf))
* **shim:** context.secret reads each secret from funcd's local API (funcd ADR-0249) ([#95](https://github.com/pyvvo/funcd-python/issues/95)) ([9d0a6d5](https://github.com/pyvvo/funcd-python/commit/9d0a6d5bf5076c8a1be843df307e6f74e6bf74e8))

## [0.13.0](https://github.com/pyvvo/funcd-python/compare/v0.12.0...v0.13.0) (2026-10-19)


### ⚠ BREAKING CHANGES

* bindings under spec.bindings and stores at the root (funcd ADR-0246, ADR-0248) ([#93](https://github.com/pyvvo/funcd-python/issues/93))

### Features

* bindings under spec.bindings and stores at the root (funcd ADR-0246, ADR-0248) ([#93](https://github.com/pyvvo/funcd-python/issues/93)) ([54060e2](https://github.com/pyvvo/funcd-python/commit/54060e25d6bacb8a650d35f9b5659a074ac57539))

## [0.12.0](https://github.com/pyvvo/funcd-python/compare/v0.11.0...v0.12.0) (2026-10-19)


### Features

* **shim:** context.config, context.secret and context.catalog (funcd ADR-0245) ([#90](https://github.com/pyvvo/funcd-python/issues/90)) ([04dc44a](https://github.com/pyvvo/funcd-python/commit/04dc44a9d18992e686c7b227ac1e0a7c4fbdaa78))

## [0.11.0](https://github.com/pyvvo/funcd-python/compare/v0.10.1...v0.11.0) (2026-10-17)


### ⚠ BREAKING CHANGES

* **examples:** the ADR-0241 exposure shape in the catalog and releve examples ([#88](https://github.com/pyvvo/funcd-python/issues/88))

### Features

* **examples:** the ADR-0241 exposure shape in the catalog and releve examples ([#88](https://github.com/pyvvo/funcd-python/issues/88)) ([891c85b](https://github.com/pyvvo/funcd-python/commit/891c85bd9cbdbfc7f3fa0db41bc0c64c3e6973d1))

## [0.10.1](https://github.com/pyvvo/funcd-python/compare/v0.10.0...v0.10.1) (2026-10-12)


### Bug Fixes

* **examples:** drop catalog.proxyHost from the example configs ([#86](https://github.com/pyvvo/funcd-python/issues/86)) ([4eba7fc](https://github.com/pyvvo/funcd-python/commit/4eba7fc7ddb197c608bb848687c4b36f566fefce))

## [0.10.0](https://github.com/pyvvo/funcd-python/compare/v0.9.0...v0.10.0) (2026-10-12)


### Features

* **examples:** sql-orders and sql-readings, SQL databases from Python (funcd FEAT-0011) ([#84](https://github.com/pyvvo/funcd-python/issues/84)) ([dc8018d](https://github.com/pyvvo/funcd-python/commit/dc8018d48763eee6c84ab2d62599c76cd6d6dcc0))

## [0.9.0](https://github.com/pyvvo/funcd-python/compare/v0.8.2...v0.9.0) (2026-10-12)


### Features

* **shim:** context.sql, SQL over the local API (funcd ADR-0233) ([#82](https://github.com/pyvvo/funcd-python/issues/82)) ([170a6d5](https://github.com/pyvvo/funcd-python/commit/170a6d5a89b16fafa0af70b80860e6fe7b3ba456))

## [0.8.2](https://github.com/pyvvo/funcd-python/compare/v0.8.1...v0.8.2) (2026-10-12)


### Bug Fixes

* **examples:** catalog-quack's Quack client follows funcd's engine to duckdb 1.5.6 ([#80](https://github.com/pyvvo/funcd-python/issues/80)) ([ad9e0c9](https://github.com/pyvvo/funcd-python/commit/ad9e0c9213dada0446ae25e65c72ae322a191db4))

## [0.8.1](https://github.com/pyvvo/funcd-python/compare/v0.8.0...v0.8.1) (2026-10-11)


### Bug Fixes

* **bundle:** pin the base image by digest and check the DuckDB extensions ([#77](https://github.com/pyvvo/funcd-python/issues/77)) ([095ba8a](https://github.com/pyvvo/funcd-python/commit/095ba8a9d556766227b46a7588b09d179d3e0ba3))

## [0.8.0](https://github.com/pyvvo/funcd-python/compare/v0.7.0...v0.8.0) (2026-10-11)


### Features

* **shim:** the handler reads its deadline and a late call is stopped (funcd ADR-0226) ([#74](https://github.com/pyvvo/funcd-python/issues/74)) ([7f0acbf](https://github.com/pyvvo/funcd-python/commit/7f0acbfd8bdfcc2f6dd694a009e6cd6626673c79))

## [0.7.0](https://github.com/pyvvo/funcd-python/compare/v0.6.0...v0.7.0) (2026-10-10)


### Features

* **shim:** readiness checks the function's declared dependencies (funcd ADR-0215) ([#72](https://github.com/pyvvo/funcd-python/issues/72)) ([6034cc1](https://github.com/pyvvo/funcd-python/commit/6034cc19bd13b72139ebe3fcaa8e5e92ad7f462f))

## [0.6.0](https://github.com/pyvvo/funcd-python/compare/v0.5.1...v0.6.0) (2026-10-07)


### ⚠ BREAKING CHANGES

* **shim:** signed_url takes expiry as a duration string ([#69](https://github.com/pyvvo/funcd-python/issues/69))

### Features

* **shim:** signed_url takes expiry as a duration string ([#69](https://github.com/pyvvo/funcd-python/issues/69)) ([eb19b99](https://github.com/pyvvo/funcd-python/commit/eb19b99f06569e65563818b058f63c5891568541))

## [0.5.1](https://github.com/pyvvo/funcd-python/compare/v0.5.0...v0.5.1) (2026-10-05)


### Bug Fixes

* **examples:** accept big in the log-burst input contract ([#67](https://github.com/pyvvo/funcd-python/issues/67)) ([d7171c1](https://github.com/pyvvo/funcd-python/commit/d7171c1acdb4bddd91bf15d6834e6362156316f6))

## [0.5.0](https://github.com/pyvvo/funcd-python/compare/v0.4.0...v0.5.0) (2026-10-05)


### Features

* **shim:** bound each log record and line-buffer stdout ([#64](https://github.com/pyvvo/funcd-python/issues/64)) ([be72eab](https://github.com/pyvvo/funcd-python/commit/be72eabbefddfda72568fc70a6d4ff497095a84e))
* **shim:** send traceparent and emit a CLIENT span from context.invoke ([#66](https://github.com/pyvvo/funcd-python/issues/66)) ([cd5e1e6](https://github.com/pyvvo/funcd-python/commit/cd5e1e614f55bdacc9f160be375700b60a57219c))

## [0.4.0](https://github.com/pyvvo/funcd-python/compare/v0.3.6...v0.4.0) (2026-10-05)


### Features

* **shim:** load pool members on their own and name the member on every channel ([#62](https://github.com/pyvvo/funcd-python/issues/62)) ([cef420a](https://github.com/pyvvo/funcd-python/commit/cef420abe8bcf8af98c6aaa06ec7f7e393146d37))

## [0.3.6](https://github.com/pyvvo/funcd-python/compare/v0.3.5...v0.3.6) (2026-10-05)


### Bug Fixes

* **shim:** bound the int64 format to the JSON safe-integer range ([#58](https://github.com/pyvvo/funcd-python/issues/58)) ([b172a72](https://github.com/pyvvo/funcd-python/commit/b172a724cf3b7cae2113f64438097bdb9b6f8f3d))

## [0.3.5](https://github.com/pyvvo/funcd-python/compare/v0.3.4...v0.3.5) (2026-10-03)


### Bug Fixes

* **shim:** keep identical silver rows, name hello-world handler ([#56](https://github.com/pyvvo/funcd-python/issues/56)) ([3c7d184](https://github.com/pyvvo/funcd-python/commit/3c7d1847c07d127548d392d88a12b7f532ca7d43))

## [0.3.4](https://github.com/pyvvo/funcd-python/compare/v0.3.3...v0.3.4) (2026-10-03)


### Bug Fixes

* **shim:** harden pool, bundler and examples (14 reviewed fixes) ([#52](https://github.com/pyvvo/funcd-python/issues/52)) ([d436641](https://github.com/pyvvo/funcd-python/commit/d436641505835995437eb2d095a61094d65e9433))

## [0.3.3](https://github.com/pyvvo/funcd-python/compare/v0.3.2...v0.3.3) (2026-10-03)


### Bug Fixes

* **shim:** match Node wire bytes, isolate pool members, fix examples ([#36](https://github.com/pyvvo/funcd-python/issues/36)) ([709249d](https://github.com/pyvvo/funcd-python/commit/709249de74e6c35ffc155669614c65539099d135))

## [0.3.2](https://github.com/pyvvo/funcd-python/compare/v0.3.1...v0.3.2) (2026-10-02)


### Bug Fixes

* **shim:** harden replies, logging, pool isolation and async handlers ([#19](https://github.com/pyvvo/funcd-python/issues/19)) ([90e0d47](https://github.com/pyvvo/funcd-python/commit/90e0d47a965897afd3ac0fb623454a519d85d812))

## [0.3.1](https://github.com/pyvvo/funcd-python/compare/v0.3.0...v0.3.1) (2026-10-02)


### Bug Fixes

* **bundle:** exit 2 on a usage error and check the vendored tree as built ([#14](https://github.com/pyvvo/funcd-python/issues/14)) ([ff8a410](https://github.com/pyvvo/funcd-python/commit/ff8a410bf6699d7704d7fccee6c97b8f80d20120))

## [0.3.0](https://github.com/pyvvo/funcd-python/compare/v0.2.0...v0.3.0) (2026-10-02)


### Features

* add funcd-bundle and build the examples with it ([#12](https://github.com/pyvvo/funcd-python/issues/12)) ([e553def](https://github.com/pyvvo/funcd-python/commit/e553def39c28eb24b7390ba1aab4ab7d17a563c6))

## [0.2.0](https://github.com/pyvvo/funcd-python/compare/v0.1.0...v0.2.0) (2026-09-27)


### Features

* **shim:** publish funcd-shim to PyPI ([#8](https://github.com/pyvvo/funcd-python/issues/8)) ([7a8b4f4](https://github.com/pyvvo/funcd-python/commit/7a8b4f4681a46a4b67584af064e0cb7fe634d8f2))
