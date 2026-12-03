import { useSyncExternalStore } from "react";

// Phones held upright, and phones on their side: those are wide but short, with a touch
// screen. The desktop app's window never gets narrower than 960px, so it never matches.
export const PHONE_LAYOUT_QUERY = "(max-width: 759px), (pointer: coarse) and (max-height: 500px)";

// On <html>, so CSS for what renders outside the shell (dialogs, sheets, settings) can follow the
// same switch as the shell itself.
export const PHONE_LAYOUT_CLASS = "is-phone-layout";

// Every message asks, so they share one query rather than each making their own.
let sharedQuery: MediaQueryList | null | undefined;

function phoneQuery(): MediaQueryList | null {
    if (sharedQuery === undefined) {
        sharedQuery =
            typeof window !== "undefined" && typeof window.matchMedia === "function"
                ? window.matchMedia(PHONE_LAYOUT_QUERY)
                : null;
    }
    return sharedQuery;
}

export function isPhoneLayout(): boolean {
    return phoneQuery()?.matches ?? false;
}

function subscribe(onChange: () => void): () => void {
    const query = phoneQuery();
    if (!query) {
        return () => undefined;
    }
    query.addEventListener("change", onChange);
    return () => query.removeEventListener("change", onChange);
}

export function usePhoneLayout(): boolean {
    return useSyncExternalStore(subscribe, isPhoneLayout, () => false);
}

// The phone layout sizes itself to the visible part of the page, which shrinks when the
// on-screen keyboard opens; without this the message box ends up under the keyboard on iPhones.
export function installPhoneLayout(): void {
    const query = phoneQuery();
    if (!query || typeof document === "undefined") {
        return;
    }

    const root = document.documentElement;
    const applyClass = (): void => {
        root.classList.toggle(PHONE_LAYOUT_CLASS, query.matches);
    };
    applyClass();
    query.addEventListener("change", applyClass);

    const viewport = window.visualViewport;
    if (!viewport) {
        return;
    }
    const applyViewport = (): void => {
        const height = Math.round(viewport.height);
        const followed = Math.max(0, Math.round(viewport.offsetTop));
        // While typing, the keyboard decides where the page sits, so follow it exactly. An iPhone
        // home-screen app shrinks innerHeight along with the keyboard, so the cap below would be 0 there
        // and the app would stay put while the page scrolls it out of sight.
        // Otherwise never further down than leaves the bottom on screen: after turning an iPhone back
        // upright, Safari can keep an offset from the sideways layout, which pushed the message box out
        // of sight.
        const room = Math.max(0, Math.round(window.innerHeight) - height);
        const offset = isTyping() ? followed : Math.min(followed, room);
        root.style.setProperty("--app-height", `${height}px`);
        root.style.setProperty("--app-offset-top", `${offset}px`);
    };
    applyViewport();
    viewport.addEventListener("resize", applyViewport);
    viewport.addEventListener("scroll", applyViewport);

    // Turning the phone: Safari reports the new size in steps and sometimes sends no event for the
    // last one, and leaves the page scrolled. Measure again as it settles, and scroll the page back
    // to the top unless someone is typing (then the keyboard decides where the page sits).
    let settleTimers: number[] = [];
    const onTurn = (): void => {
        for (const timer of settleTimers) {
            window.clearTimeout(timer);
        }
        settleTimers = [0, 100, 300, 600, 1000].map((delay) =>
            window.setTimeout(() => {
                if (!isTyping() && (window.scrollX !== 0 || window.scrollY !== 0)) {
                    window.scrollTo(0, 0);
                }
                applyViewport();
            }, delay),
        );
    };
    window.addEventListener("orientationchange", onTurn);
    screen.orientation?.addEventListener?.("change", onTurn);
    window.addEventListener("resize", onTurn);
}

function isTyping(): boolean {
    const active = document.activeElement as HTMLElement | null;
    if (!active) {
        return false;
    }
    return active.tagName === "TEXTAREA" || active.tagName === "INPUT" || active.isContentEditable;
}
