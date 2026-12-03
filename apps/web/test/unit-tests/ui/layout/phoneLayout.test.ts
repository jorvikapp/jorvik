import { afterEach, describe, expect, it, vi } from "vitest";

class FakeViewport extends EventTarget {
    public height = 700;
    public offsetTop = 0;
}

async function install(viewport: FakeViewport, innerHeight: number): Promise<void> {
    vi.resetModules();
    Object.defineProperty(window, "innerHeight", { configurable: true, value: innerHeight });
    Object.defineProperty(window, "visualViewport", { configurable: true, value: viewport });
    window.matchMedia = ((query: string) => ({
        matches: true,
        media: query,
        addEventListener: () => undefined,
        removeEventListener: () => undefined,
    })) as unknown as typeof window.matchMedia;
    const { installPhoneLayout } = await import("../../../../src/ui/layout/phoneLayout");
    installPhoneLayout();
}

const css = (name: string): string => document.documentElement.style.getPropertyValue(name);

describe("installPhoneLayout", () => {
    afterEach(() => {
        vi.useRealTimers();
        document.documentElement.removeAttribute("style");
    });

    it("follows the visible part of the page (the keyboard open)", async () => {
        const viewport = new FakeViewport();
        await install(viewport, 800);
        viewport.height = 450;
        viewport.offsetTop = 300;
        viewport.dispatchEvent(new Event("resize"));
        expect(css("--app-height")).toBe("450px");
        expect(css("--app-offset-top")).toBe("300px");
    });

    it("follows the keyboard while typing even when the page height shrinks with it (an iPhone home-screen app)", async () => {
        const viewport = new FakeViewport();
        await install(viewport, 800);
        const box = document.createElement("textarea");
        document.body.append(box);
        box.focus();
        try {
            Object.defineProperty(window, "innerHeight", { configurable: true, value: 450 });
            viewport.height = 450;
            viewport.offsetTop = 300;
            viewport.dispatchEvent(new Event("resize"));
            expect(css("--app-height")).toBe("450px");
            expect(css("--app-offset-top")).toBe("300px");
        } finally {
            box.remove();
        }
    });

    it("never sits so far down that the bottom is off screen (an offset left over from turning the phone)", async () => {
        const viewport = new FakeViewport();
        await install(viewport, 800);
        viewport.height = 800;
        viewport.offsetTop = 60;
        viewport.dispatchEvent(new Event("scroll"));
        expect(css("--app-height")).toBe("800px");
        expect(css("--app-offset-top")).toBe("0px");
    });

    it("measures again while a turn settles, and scrolls the page back to the top", async () => {
        vi.useFakeTimers();
        const viewport = new FakeViewport();
        await install(viewport, 800);
        const scrollTo = vi.fn();
        window.scrollTo = scrollTo as unknown as typeof window.scrollTo;
        Object.defineProperty(window, "scrollY", { configurable: true, value: 40 });
        window.dispatchEvent(new Event("orientationchange"));
        // Safari's last size arrives late and without an event.
        viewport.height = 760;
        vi.advanceTimersByTime(1000);
        expect(css("--app-height")).toBe("760px");
        expect(scrollTo).toHaveBeenCalledWith(0, 0);
        Object.defineProperty(window, "scrollY", { configurable: true, value: 0 });
    });
});
