# Календарь звонков

[![hexlet-check](https://github.com/syashin90/ai-for-developers-project-387/actions/workflows/hexlet-check.yml/badge.svg)](https://github.com/syashin90/ai-for-developers-project-387/actions)
[![CI](https://github.com/syashin90/ai-for-developers-project-387/actions/workflows/ci.yml/badge.svg)](https://github.com/syashin90/ai-for-developers-project-387/actions)

Сервис бронирования встреч: один предопределённый владелец создаёт типы встреч, гость без регистрации выбирает свободный слот на ближайшие 14 дней. Время хранится и отображается в UTC.

Учебный проект Хекслета: https://ru.hexlet.io/programs/ai-for-developers
Как это должно работать: https://files.hexlet.app/a/2ipc5m

## Работающее приложение

Приложение из первого проекта доступно по адресу: **https://calendar-qm49.onrender.com**. Проверка живости — https://calendar-qm49.onrender.com/healthz (отвечает `200`). Это деплой проекта `ai-for-developers-project-386`; новый репозиторий пока использует его как демо.

## Исходный проект

Приложение перенесено из первого проекта «Календарь звонков» — [`syashin90/ai-for-developers-project-386`](https://github.com/syashin90/ai-for-developers-project-386). Исходные материалы остаются в нём и служат точкой отсчёта для этого репозитория:

- [Исходная спецификация бронирования](https://github.com/syashin90/ai-for-developers-project-386/blob/main/docs/specs/booking.md) — доменные правила, API и границы тестирования.
- [Исходные требования и сценарии](https://github.com/syashin90/ai-for-developers-project-386/blob/main/docs/requirements.md) — роли, потоки и ограничения.
- [Исходные архитектурные решения (ADR)](https://github.com/syashin90/ai-for-developers-project-386/tree/main/docs/adr) — принятые решения первого проекта.
- [Исходная карта решений wayfinder](https://github.com/syashin90/ai-for-developers-project-386/blob/main/.scratch/wayfinder/map.md) — решения и тикеты этапа реализации.

Копии словаря, спецификации и ADR лежат и в этом репозитории: [`GLOSSARY.md`](GLOSSARY.md), [`docs/specs/booking.md`](docs/specs/booking.md), [`docs/adr/`](docs/adr/).

## Документация

- [Требования и сценарии](docs/requirements.md) — роли, потоки, обязательные функции, ограничения и требования к генерации клиента.
- [Спецификация бронирования](docs/specs/booking.md) — доменные правила, API, ошибки и границы тестирования.
- [Карта решений wayfinder](.scratch/wayfinder/map.md) — исторические решения и тикеты первого проекта; их номера относятся к `386` и не синхронизируются с issues этого репозитория.
- [GLOSSARY.md](GLOSSARY.md) — словарь предметной области.
- [docs/adr/](docs/adr/) — принятые архитектурные решения.
- [AGENTS.md](AGENTS.md) — рабочие команды, структура и соглашения для человека и агента.

## Стек

- **Go 1.22.12**, стандартный `net/http`, `pgx/v5`.
- **Postgres 16**, миграции [goose](https://github.com/pressly/goose).
- **Go templates + HTMX + Tailwind** — Tailwind компилируется в `web/static/app.css`, Node нужен только для сборки стилей.
- **Docker / Docker Compose**.
- **[mise](https://mise.jdx.dev)** — версии инструментов и задачи; Go и Node зафиксированы в `mise.toml`.
- Contract-first: TypeSpec → OpenAPI 3.0 → Go-типы, сгенерированные `net/http`-маршруты и TypeScript SDK для формы бронирования.

## Быстрый старт

Всё в Docker:

```bash
docker compose up --build -d
# http://localhost:8080
# http://localhost:8080/healthz
```

Локально с [mise](https://mise.jdx.dev) (версии Go и Node зафиксированы в `mise.toml`):

```bash
mise install
mise run setup   # Go- и Node-зависимости
mise run db      # Postgres в фоне
mise run seed    # демо-тип встречи
mise run run     # http://localhost:8080
```

Без mise — те же действия через `make`:

```bash
make setup
docker compose up -d db
make run
```

Остановить:

```bash
docker compose down
```

## Короткий маршрут: тип встречи → запись у владельца

После запуска из «Быстрого старта»:

1. Откройте `/admin` и создайте тип встречи: название, описание и длительность.
2. Убедитесь, что тип появился на `/` в списке активных.
3. Откройте тип, выберите дату и свободный слот, укажите имя и email и подтвердите запись.
4. Откройте `/events` — созданная запись появится в предстоящих встречах владельца.

На публичном деплое те же пути: `https://calendar-qm49.onrender.com/admin`, `/` и `/events`. Подробные сценарии с альтернативными потоками — [гость](docs/requirements.md#3-сценарий-гостя) и [владелец](docs/requirements.md#4-сценарий-владельца).

## Проверки

Одна команда — локально и в GitHub Actions:

```bash
mise run verify   # или make verify без mise
```

Она запускает:

- `gofmt`-проверку;
- `go vet`;
- `staticcheck`;
- `go test ./...` с реальным Postgres;
- сборку бинарника;
- проверку актуальности CSS;
- проверку, что TypeSpec/OpenAPI/Go-типы/сгенерированные маршруты/TS SDK/бандл не разошлись, включая новые неотслеживаемые файлы генерации;
- Playwright E2E на docker-compose с реальным сервером и БД.

Быстрый вариант без браузера — `mise run check`. Только браузерные сценарии против одноразового docker-compose — `mise run browser-check` (`make browser-check`).

CI вызывается на каждый push и pull request: [`.github/workflows/ci.yml`](.github/workflows/ci.yml), использует ту же команду `make verify` и проверяет скрипт лимита авторевью. На pull request CI дополнительно проверяет заголовок PR и сообщения коммитов на Conventional Commits — без этого release-please не увидит изменение после мержа.

Независимая браузерная проверка — [`.github/workflows/browser-check.yml`](.github/workflows/browser-check.yml): основной сценарий бронирования и отмены, конфликт и тема. Артефакт `browser-check-<head SHA>` загружается всегда и содержит `browser-check/result.json` с результатом и точным head SHA PR; этот SHA должен совпадать с PR на момент решения о мерже.

## Агенты в GitHub

GitHub App на репозиторий **не установлен**. Вместо него настроен другой агент с теми же сценариями — OpenCode GitHub Action с `use_github_token: true` и проектными агентами из [`.opencode/agents/`](.opencode/agents/). Сценарии повторяют этап «Агенты в GitHub»:

| Workflow | Событие и запуск | Права | Модель | Результат |
|---|---|---|---|---|
| [`opencode.yml`](.github/workflows/opencode.yml) | `issue_comment`, `pull_request_review_comment`, `types: [created]`; команда `/oc` или `/opencode` от владельца, участника, коллаборатора или контрибьютора | `contents: write`, `pull-requests: write`, `issues: write`, `id-token: write` | `OPENCODE_MODEL` или `opencode/deepseek-v4.1-flash-free` | ответ в issue/PR, ветка, коммиты и pull request |
| [`opencode-triage.yml`](.github/workflows/opencode-triage.yml) | `issues`, `types: [opened]`; только issue от человека | `contents: read`, `issues: write`, `id-token: write` | та же | спецификация, критерии приёмки и связанные issues |
| [`opencode-review.yml`](.github/workflows/opencode-review.yml) | `pull_request`: `opened`, `synchronize`, `reopened`, `ready_for_review`; только не-draft PR от человека, кроме release-please PR | `contents: read`, `actions: read`, `pull-requests: write`, `issues: write`, `id-token: write` | `OPENCODE_REVIEW_MODEL`, `OPENCODE_MODEL` или та же | независимые замечания в PR без правок кода; общий итог + комментарий к строке diff; лимит запусков на PR; новый коммит отменяет прошлый прогон |
| [`opencode-audit.yml`](.github/workflows/opencode-audit.yml) | `schedule` (`0 9 * * 1`) и `workflow_dispatch` | `contents: read`, `issues: write`, `id-token: write` | `OPENCODE_AUDIT_MODEL`, `OPENCODE_MODEL` или та же | отчёт публичного сервиса + не более одного нового issue по новой находке, без дублей |

Команды вызова зафиксированы явно: `mentions: '/oc,/opencode'` в `opencode.yml`. В остальных workflow комментария-триггера нет, поэтому `mentions` не применяется.

### Демонстрационный цикл PR

- **Шаблон PR** — [`.github/pull_request_template.md`](.github/pull_request_template.md): связанные тикеты, исходное обращение и спецификация в GitHub Issues, что изменено, проверки, обоснование глубины проверки последствиями ошибки, риск, способ отката, согласование человеком и ревью.
- **Критерии ревью** — [`REVIEW.md`](REVIEW.md): доменные правила календаря, API, UI, тесты, безопасность и процесс. `opencode-review.yml` явно передаёт `REVIEW.md` независимому ревьюеру; ревьюер оставляет общий комментарий в обсуждении PR и хотя бы один комментарий к строке diff.
- **Агент реализации** — `/oc` запускает `implement-spec`: для спецификации со связанными тикетами он следует скиллу `implement-spec`, заполняет шаблон PR, указывает результаты тикетов, исходное обращение и спецификацию; замечания ревью разбирает и коммитит правки в ту же ветку.
- **Лимит запусков** — `scripts/check-pr-run-limit.sh` выполняется до вызова модели и считает прошлые запуски `opencode-review.yml` на этом PR. Предел задаёт переменная `OPENCODE_REVIEW_MAX_RUNS` (по умолчанию 3). При исчерпании job останавливается, а в PR публикуется отказ с причиной, head SHA и ссылкой на логи.
- **Браузерная проверка** — [`.github/workflows/browser-check.yml`](.github/workflows/browser-check.yml) независимо запускает `make browser-check`: Playwright проверяет основной сценарий бронирования/отмены, конфликтный сценарий и сиреневую тему. Артефакт `browser-check-<head SHA>` загружается всегда и содержит `browser-check/result.json` с результатом, точным head SHA PR, номером PR и ссылкой на run, а также отчёты Playwright.

### Аудит по расписанию

[`.github/workflows/opencode-audit.yml`](.github/workflows/opencode-audit.yml) запускается по расписанию `0 9 * * 1` (каждый понедельник в 09:00 UTC) и вручную: **Actions → OpenCode audit → Run workflow** из ветки `main`.

- **Сбор данных (`collect`).** Читает переменную репозитория `APP_URL` (если она не задана, используется прежний рабочий адрес `https://calendar-qm49.onrender.com`) и запускает [`scripts/audit-public-app.py`](scripts/audit-public-app.py). Скрипт проверяет `/healthz`, `/`, `/book`, `/events`, `/admin`, `/api/event-types`, `/nonexistent`, сиреневую тему и security headers. Результат сохраняется в `audit-report/summary.md` и `audit-report/health.json` и загружается артефактом **`audit-report`** (хранение 30 дней).
- **Агент (`audit`).** Скачивает отчёт и передаёт его агенту `audit` с инструкцией: прочитать `audit-report/summary.md` и `audit-report/health.json`, найти **все** существующие issues через `gh issue list --state all --limit 100 --json number,title,body,state,url` и создать не более одного нового issue только по новой находке. Новый issue получает маркер `<!-- opencode-triaged -->` и метку `needs-triage`; при уже существующей находке дубликат не создаётся. Итог работы агент сохраняет в `audit-report/agent.md`, который загружается артефактом **`audit-agent-report`** (хранение 30 дней) и дублируется в step summary. Код приложения не меняется, коммиты и PR не создаются.
- **Ограничения.** `timeout-minutes`: 10 у `collect`, 20 у `audit`; `concurrency: group: opencode-audit, cancel-in-progress: false`; права `contents: read`, `issues: write`, `id-token: write`; token-режим `use_github_token: true`, `share: false`. OpenCode action закреплён в [`.github/actions/opencode/action.yml`](.github/actions/opencode/action.yml) с аутентифицированным запросом версии, чтобы не падать на rate limit GitHub API на общем раннере.
- **Проверенный ручной запуск.** [Run 49797757425](https://github.com/syashin90/ai-for-developers-project-387/actions/runs/49797757425) (первый запуск из `main`) собрал отчёт и создал issue [#18](https://github.com/syashin90/ai-for-developers-project-387/issues/18) `fix(security): add baseline security headers to public responses`. Повторный запуск с теми же данными [run 49800431928](https://github.com/syashin90/ai-for-developers-project-387/actions/runs/49800431928) завершился успешно и **не создал дубликат**: issue #18 остался единственным по этой находке.
- **Где хранится результат.** Артефакты запуска `audit-report` (`summary.md`, `health.json`) и `audit-agent-report` (`agent.md`), а также step summary запуска. Локальный каталог `audit-report/` добавлен в `.gitignore` и в репозиторий не коммитится.

### Безопасность и ограничения

- **События.** У комментариев указан `types: [created]`; правки и удаления комментариев агента не будят.
- **Доверенный участник.** `opencode.yml` запускается только при `author_association` = `OWNER`, `MEMBER`, `COLLABORATOR` или `CONTRIBUTOR`. В открытом репозитории иначе любой мог бы тратить минуты Actions и лимит модели.
- **Боты.** Условия `sender.type != 'Bot'` и `comment.user.type != 'Bot'` не дают агенту отвечать на свой же ответ и не запускают триаж на issue от release-please/Dependabot.
- **Форки.** PR из недоверенных форков не получают секреты репозитория; агент не сможет потратить `OPENCODE_API_KEY` или писать токеном.
- **Тайм-ауты.** У заданий заданы `timeout-minutes`: 15 для комментария, триажа и ревью, 10 для сбора отчёта аудита и 20 для запуска агента аудита.
- **Параллельность.** У комментария, триажа и ревью `cancel-in-progress: true`; у аудита — `false`, чтобы ручной запуск не дублировал плановый.
- **`id-token: write`.** Присутствует во всех workflow. В текущем token-режиме (`use_github_token: true`) OIDC-обмен не выполняется, но permission уже готов для стандартного режима.
- **`persist-credentials: false`.** Стоит у всех `actions/checkout`: токен раннера не остаётся в `.git/config`. В `opencode.yml` push настраивается отдельным inline `credential.helper`, который берёт токен из `env` в момент git-операции.
- **`share: false`.** Во всех workflow сессия агента не публикуется: в публичном репозитории дефолт OpenCode — `share: true`, а в сессии видны вывод команд и фрагменты кода.
- **Лимит авторевью.** До вызова модели `scripts/check-pr-run-limit.sh` проверяет число прошлых запусков `opencode-review.yml` на PR (по умолчанию 3, переменная `OPENCODE_REVIEW_MAX_RUNS`). При исчерпании агент не вызывается: в PR уходит отказ с причиной, head SHA и ссылкой на логи.
- **Ключ модели.** Лежит только в GitHub Secrets (`OPENCODE_API_KEY`); в файлах репозитория его нет.
- **Мерж.** Решение остаётся за человеком: ревью-агент только оставляет замечания и не мержит; артефакт браузерной проверки должен совпадать с head SHA PR на момент мержа.

### Чем это отличается от стандартного режима с GitHub App

- **Авторизация.** Сейчас используется token-режим: `use_github_token: true` и `GITHUB_TOKEN`/`OPENCODE_GITHUB_TOKEN`. GitHub App не устанавливается, OIDC-обмен не выполняется.
- **Права.** В token-режиме права задаются `permissions` workflow и scope токена; для `/oc fix` нужен `contents: write`. В стандартном режиме приложение `opencode-agent` обменивает OIDC-токен на токен установки, а read-only заданиям достаточно `contents: read`, `id-token: write` и `persist-credentials: false` — эти настройки уже стоят в `opencode-triage.yml` и `opencode-review.yml`.
- **Автор действий.** В token-режиме комментарии и PR идут от `github-actions[bot]` или владельца PAT; в стандартном режиме — от бота приложения.
- **Цепочки.** Встроенный `GITHUB_TOKEN` не запускает следующие workflow. Для цепочек нужен PAT в `OPENCODE_GITHUB_TOKEN`; в стандартном режиме цепочки идут от identity приложения.
- **Переход.** Установите GitHub App `opencode-agent`, уберите `use_github_token` из нужных workflow и оставьте `id-token: write`; `persist-credentials: false` уже задан. Для read-only заданий `contents: read` уже достаточно.

### Включение

1. Создайте API-ключ в [OpenCode Console](https://opencode.ai/console): войдите, добавьте кредиты и создайте ключ для внешнего клиента. Затем в GitHub откройте **Settings → Secrets and variables → Actions → New repository secret**, имя — `OPENCODE_API_KEY`, значение — созданный ключ. Ключ нужен и для бесплатной модели `opencode/deepseek-v4.1-flash-free`; доступа из учебного окружения OpenCode недостаточно, потому что GitHub Actions не может использовать вашу локальную сессию.
2. По желанию добавьте `OPENCODE_GITHUB_TOKEN` — fine-grained PAT с `Contents: write`, `Pull requests: write`, `Issues: write`, чтобы работали цепочки и действия от вашего имени.
3. По желанию задайте переменные `OPENCODE_MODEL`, `OPENCODE_REVIEW_MODEL`, `OPENCODE_AUDIT_MODEL`; по умолчанию используется `opencode/deepseek-v4.1-flash-free`. Предел авторевью на PR задаёт `OPENCODE_REVIEW_MAX_RUNS` (по умолчанию `3`). Для аудита задайте переменную `APP_URL` с адресом приложения; если она не задана, используется `https://calendar-qm49.onrender.com`.
4. Без `OPENCODE_API_KEY` workflow завершаются с предупреждением и ничего не меняют.

Если в Actions появляется `Model access is disabled`, включите модель в OpenCode Console → **Models** или задайте `OPENCODE_MODEL` / `OPENCODE_REVIEW_MODEL` / `OPENCODE_AUDIT_MODEL` на доступную.

Если у вас уже есть ключ другого провайдера, можно не заводить OpenCode-ключ: замените в workflow `OPENCODE_API_KEY` на `ANTHROPIC_API_KEY`, `OPENAI_API_KEY` или `DEEPSEEK_API_KEY`, а модель — на соответствующую, например `anthropic/claude-sonnet-5-5` или `deepseek/deepseek-flash`.

Локально те же сценарии доступны через OpenCode и `gh`: агенты лежат в `.opencode/agents/`, правила трекера и меток — в `docs/agents/`, навыки — в `.agents/skills/`.

На свежем раннере ничего доустанавливать не нужно: `.agents/skills/` и `docs/agents/` лежат в репозитории и попадают в checkout. OpenCode автоматически обнаруживает `.agents/skills` как project compatibility source, а агенты читают `docs/agents/issue-tracker.md` и `docs/agents/triage-labels.md` перед работой с issues.

Если позже установить GitHub App `opencode-agent`, те же workflow можно перевести на OIDC: убрать `use_github_token`, добавить `id-token: write` и не хранить PAT.

## Деплой

**Публичная ссылка: https://calendar-qm49.onrender.com**

### Render (рекомендуется)

В репозитории есть [`render.yaml`](render.yaml) (Docker, health `/healthz`) и проектная MCP-конфигурация [`.opencode/opencode.jsonc`](.opencode/opencode.jsonc) с hosted MCP `https://mcp.render.com/mcp`.

Render MCP использует API-ключ через env, потому что этот клиент не поддерживает Render OAuth (dynamic client registration):

1. Создайте API key в Render → Account Settings → API Keys.
2. Задайте `RENDER_API_KEY` в окружении, из которого запускается OpenCode. В конфиг ключ не записывается: там `Bearer {env:RENDER_API_KEY}`.
3. Через Render MCP создайте Postgres и web service из репозитория; задайте `DATABASE_URL` и `AUTO_MIGRATE=true`.
4. Render собирает `Dockerfile`, сам передаёт `PORT`, приложение стартует автоматически. Проверьте `/healthz` и добавьте публичный URL в этот раздел.

Если MCP недоступен, используйте Render Dashboard → **New → Blueprint** и [`render.yaml`](render.yaml), затем создайте Postgres и задайте `DATABASE_URL`.

### Railway (альтернатива)

1. В OpenCode откройте `/mcps`, выберите `railway` и войдите через OAuth.
2. Создайте проект и Postgres. Задайте `DATABASE_URL` (connection string Postgres) и `AUTO_MIGRATE=true`.
3. Задеплойте репозиторий: Railway собирает `Dockerfile`, сам передаёт `PORT`.
4. Конфиг — [`railway.json`](railway.json).

### Запуск без БД

Без `DATABASE_URL` приложение всё равно стартует: главная отвечает `200` в degraded-режиме, `/healthz` — `503`. Для полноценной работы нужен Postgres.

### Хранение данных

- Postgres хранит данные между перезапусками app-контейнера.
- Docker Compose volume `pgdata` переживает `docker compose down`; `docker compose down -v` удаляет данные.
- Railway/Neon хранят данные в БД, пока сервис или база не удалены; перезапуск контейнера данные не сбрасывает.
- Render Postgres (free) хранит данные при перезапусках web service, но бесплатная база истекает 2027-01-08; после удаления/истечения БД данные сбрасываются. Web service на free-плане засыпает и просыпается при первом запросе.
- Без `DATABASE_URL` приложение не сохраняет данные.

## Релизы

Релизы ведёт `release-please` при пуше в `main`: собирает changelog и версию из Conventional Commits. Workflow — [`.github/workflows/release-please.yml`](.github/workflows/release-please.yml). Он берёт токен из `RELEASE_PLEASE_TOKEN`, затем из `OPENCODE_GITHUB_TOKEN`, затем из `GITHUB_TOKEN`. Если используется только `GITHUB_TOKEN`, включите в настройках репозитория **Settings → Actions → General → Allow GitHub Actions to create and approve pull requests**.

CI дополнительно сверяет заголовок release-PR с версией в начале `CHANGELOG.md`: если release-please обновит ветку, а заголовок останется старым, PR не пройдёт проверку и после мержа не возникнет конфликт `Release already_exists` с уже существующим тегом.

Дополнительные команды:

```bash
mise run test          # только тесты
mise run lint          # линтеры
mise run css           # пересобрать Tailwind CSS после правок шаблонов
mise run generate      # пересобрать OpenAPI и Go-типы из TypeSpec
mise run seed          # демо-типы встреч
mise run e2e           # Playwright E2E (нужен запущенный сервер)
mise run verify        # все проверки + E2E (Docker)
make fmt               # форматирование
make hooks             # pre-commit hook: gofmt + vet
mise run migrate       # применить миграции вручную
```

## Переменные окружения

| Переменная | По умолчанию | Назначение |
|---|---|---|
| `PORT` | `8080` | HTTP-порт |
| `DATABASE_URL` | локальный Postgres | Строка подключения |
| `AUTO_MIGRATE` | `true` | Применять миграции при старте |

## Структура

```text
cmd/app/          HTTP-приложение
cmd/migrate/      запуск миграций
cmd/seed/         демо-данные
api/              TypeSpec-контракт и OpenAPI
internal/api/     сгенерированные Go-типы
internal/booking/ слоты, валидация, пересечения
internal/store/   запросы к Postgres
internal/         конфигурация, БД, health, сервер
migrations/       embedded goose-миграции
web/templates/    Go-шаблоны
web/static/       статика
e2e/              Playwright-сценарий
docs/             требования, спецификация, ADR
REVIEW.md         критерии независимого ревью
.github/          workflow, шаблон PR
.opencode/agents/ проектные агенты
scripts/          скрипты аудита, лимита и теста лимита авторевью
```

## Статус

- [x] Go-сервер с graceful shutdown и `/healthz`;
- [x] Postgres, goose-миграции, авто-применение;
- [x] TypeSpec → OpenAPI 3.0 → Go-типы;
- [x] типы встреч: создание, список, архивация, `/admin`;
- [x] доступность на 14 дней и `/book/{id}`;
- [x] создание встречи с защитой от конфликтов и конкурентных запросов;
- [x] `/events` и отмена встречи;
- [x] unit, API-интеграционные и Playwright E2E тесты;
- [x] `mise run check`, CI с Postgres и E2E, release-please;
- [x] публичный деплой Render: https://calendar-qm49.onrender.com;
- [x] asciinema-запись: [`docs/demo.cast`](docs/demo.cast).

## Демо

Запись лежит в [`docs/demo.cast`](docs/demo.cast); смотреть через `asciinema play docs/demo.cast`.

В записи показан публичный сервис: `/healthz`, сиреневая тема, создание типа встречи, доступность на 14 дней, бронирование, конфликт `409 slot_taken` на тот же слот, список предстоящих встреч, отмена и архивация типа.

---

<details>
<summary>Автоматические тесты Хекслета</summary>

Тесты запускаются на каждый коммит. За запуск отвечает файл `.github/workflows/hexlet-check.yml` — не удаляйте и не переименовывайте ни его, ни репозиторий.

</details>

## О Хекслете

[Хекслет](https://ru.hexlet.io/) — школа программирования: авторские программы обучения с практикой, поддержкой наставников и реальными проектами, которые остаются в резюме. Этот репозиторий — один из таких проектов.
