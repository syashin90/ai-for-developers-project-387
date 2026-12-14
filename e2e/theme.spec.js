const { test, expect } = require("@playwright/test");

const LILAC_PAGE_BACKGROUND = "#2E1065";
const MIN_CONTRAST = 4.5;

function hexToRgb(hex) {
    const value = hex.replace("#", "");
    return {
        r: Number.parseInt(value.slice(0, 2), 16),
        g: Number.parseInt(value.slice(2, 4), 16),
        b: Number.parseInt(value.slice(4, 6), 16),
        a: 1,
    };
}

function parseCssColor(value) {
    const match = value.match(/rgba?\(([^)]+)\)/i);
    if (!match) {
        throw new Error(`Unsupported CSS color: ${value}`);
    }
    const parts = match[1]
        .split(",")
        .map((part) => Number.parseFloat(part.trim()));
    const [r, g, b, a = 1] = parts;
    if ([r, g, b, a].some((part) => !Number.isFinite(part))) {
        throw new Error(`Unsupported CSS color: ${value}`);
    }
    return { r, g, b, a };
}

function channelToLinear(channel) {
    const value = channel / 255;
    return value <= 0.03928
        ? value / 12.92
        : ((value + 0.055) / 1.055) ** 2.4;
}

function relativeLuminance({ r, g, b }) {
    return (
        0.2126 * channelToLinear(r) +
        0.7152 * channelToLinear(g) +
        0.0722 * channelToLinear(b)
    );
}

function contrastRatio(foreground, background) {
    const light = Math.max(
        relativeLuminance(foreground),
        relativeLuminance(background),
    );
    const dark = Math.min(
        relativeLuminance(foreground),
        relativeLuminance(background),
    );
    return (light + 0.05) / (dark + 0.05);
}

async function readPageTheme(page) {
    const heading = page.getByRole("heading", { level: 1 });
    await expect(heading).toBeVisible();

    const body = await page.evaluate(() => {
        const styles = getComputedStyle(document.body);
        return { background: styles.backgroundColor, text: styles.color };
    });
    const headingColor = await heading.evaluate(
        (element) => getComputedStyle(element).color,
    );

    return { ...body, heading: headingColor };
}

// Opaque colors are required: translucent backgrounds and text make the
// WCAG contrast calculation ambiguous, so reject them before luminance.
function expectLilacTheme(theme) {
    const background = parseCssColor(theme.background);
    expect(background.a, "body background must be opaque").toBe(1);
    expect(background, "body background must match violet-950").toEqual(
        hexToRgb(LILAC_PAGE_BACKGROUND),
    );

    for (const [label, color] of [
        ["body text", theme.text],
        ["heading text", theme.heading],
    ]) {
        const parsed = parseCssColor(color);
        expect(parsed.a, `${label} must be opaque`).toBe(1);
        const ratio = contrastRatio(parsed, background);
        expect(ratio, `${label} contrast against body background`).toBeGreaterThanOrEqual(
            MIN_CONTRAST,
        );
    }
}

for (const path of ["/", "/book", "/events", "/admin"]) {
    test(`lilac theme and readable text on ${path}`, async ({ page }) => {
        await page.goto(path);
        expectLilacTheme(await readPageTheme(page));
    });
}

test("semi-transparent body background is rejected", async ({ page }) => {
    await page.goto("/");
    await page.evaluate(() => {
        document.body.style.backgroundColor = "rgba(46, 16, 101, 0.5)";
    });
    await expect(async () => {
        expectLilacTheme(await readPageTheme(page));
    }).rejects.toThrow("body background must be opaque");
});

test("semi-transparent body text is rejected", async ({ page }) => {
    await page.goto("/");
    await page.evaluate(() => {
        document.body.style.color = "rgba(245, 243, 255, 0.5)";
    });
    await expect(async () => {
        expectLilacTheme(await readPageTheme(page));
    }).rejects.toThrow("body text must be opaque");
});

test("lilac theme and readable text on /book/{id}", async ({
    page,
    request,
}) => {
    const created = await request.post("/api/event-types", {
        data: {
            title: `E2E theme ${Date.now()}`,
            description: "Проверка сиреневой палитры",
            durationMin: 30,
        },
    });
    expect(created.status()).toBe(201);
    const eventType = await created.json();

    try {
        await page.goto(`/book/${eventType.id}`);
        expectLilacTheme(await readPageTheme(page));
    } finally {
        await request.delete(`/api/event-types/${eventType.id}`);
    }
});
