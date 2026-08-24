from playwright.sync_api import sync_playwright
import time

# ==================================================
# SETTINGS
# ==================================================

MAX_UNSEND = 300

DELAY_BETWEEN_UNSEND = 1.0
HOVER_WAIT = 0.35
MENU_WAIT = 0.20

# Normal upward scrolling
SCROLL_UP = 320
SCROLL_WAIT = 0.65

# If we aren't finding anything, become more aggressive.
MAX_EMPTY_SCANS = 80

# Every few empty scans, perform a stronger upward scroll.
BOOST_EVERY = 5
BOOST_SCROLL = 850


with sync_playwright() as p:

    browser = p.chromium.launch_persistent_context(
        user_data_dir="./instagram_session",
        headless=False
    )

    page = browser.pages[0]

    page.goto(
        "https://www.instagram.com/direct/inbox/",
        wait_until="domcontentloaded"
    )

    print("\n====================================")
    print(" INSTAGRAM DM UNSEND")
    print(" SMART SCROLL MODE")
    print("====================================")

    print("\nOpen the correct Instagram DM.")

    input(
        "When the conversation is open, "
        "press ENTER..."
    )

    print(f"\nMaximum messages: {MAX_UNSEND}")
    print(f"Delay: {DELAY_BETWEEN_UNSEND}s")
    print("\nCtrl+C = emergency stop")

    input("\nPress ENTER to START...")

    deleted = 0
    empty_scans = 0

    try:

        while deleted < MAX_UNSEND:

            viewport = page.viewport_size

            if not viewport:
                print("Could not determine browser size.")
                break

            width = viewport["width"]
            height = viewport["height"]

            # ==========================================
            # FIND VISIBLE OUTGOING MESSAGE
            # ==========================================

            candidates = page.locator("span")
            total = candidates.count()

            found_message = False

            # Bottom -> top
            for i in range(total - 1, -1, -1):

                if deleted >= MAX_UNSEND:
                    break

                try:

                    item = candidates.nth(i)

                    if not item.is_visible():
                        continue

                    box = item.bounding_box()

                    if not box:
                        continue

                    # Ignore header
                    if box["y"] < 105:
                        continue

                    # Ignore message input area
                    if box["y"] > height - 85:
                        continue

                    # Ignore tiny elements
                    if (
                        box["width"] < 10
                        or box["height"] < 10
                    ):
                        continue

                    # Ignore giant UI containers
                    if (
                        box["width"] > 650
                        or box["height"] > 180
                    ):
                        continue

                    center_x = (
                        box["x"] +
                        box["width"] / 2
                    )

                    center_y = (
                        box["y"] +
                        box["height"] / 2
                    )

                    # ==================================
                    # RIGHT SIDE ONLY
                    # ==================================

                    if center_x < width * 0.63:
                        continue

                    # ==================================
                    # HOVER
                    # ==================================

                    page.mouse.move(
                        width * 0.50,
                        90,
                        steps=2
                    )

                    time.sleep(0.05)

                    page.mouse.move(
                        center_x,
                        center_y,
                        steps=6
                    )

                    time.sleep(HOVER_WAIT)

                    # ==================================
                    # OPEN MESSAGE MENU
                    # ==================================

                    more = page.get_by_role(
                        "button",
                        name="See more options for message"
                    )

                    if more.count() == 0:
                        continue

                    more.last.click(
                        timeout=1500
                    )

                    time.sleep(MENU_WAIT)

                    # ==================================
                    # VERIFY IT'S YOUR MESSAGE
                    # ==================================

                    unsend = page.get_by_role(
                        "button",
                        name="Unsend Unsend"
                    )

                    if unsend.count() == 0:

                        page.keyboard.press("Escape")
                        time.sleep(0.10)

                        continue

                    # ==================================
                    # UNSEND
                    # ==================================

                    print(
                        f"Unsend "
                        f"{deleted + 1}/{MAX_UNSEND}..."
                    )

                    unsend.click(
                        timeout=2000
                    )

                    page.get_by_role(
                        "button",
                        name="Unsend",
                        exact=True
                    ).click(
                        timeout=2000
                    )

                    deleted += 1
                    found_message = True

                    # We successfully found something,
                    # so reset scrolling search.
                    empty_scans = 0

                    print(
                        f"✓ {deleted}/{MAX_UNSEND}"
                    )

                    time.sleep(
                        DELAY_BETWEEN_UNSEND
                    )

                    # DOM changed after deletion.
                    break

                except Exception:

                    try:
                        page.keyboard.press("Escape")
                    except Exception:
                        pass

                    continue

            # ==========================================
            # NO OUTGOING MESSAGE FOUND
            # ==========================================

            if (
                not found_message
                and deleted < MAX_UNSEND
            ):

                empty_scans += 1

                print(
                    f"No outgoing message visible "
                    f"— scroll {empty_scans}/"
                    f"{MAX_EMPTY_SCANS}"
                )

                # ======================================
                # CHANGE MOUSE POSITION
                # ======================================

                # Cycle through several safe positions
                # inside the conversation.
                mode = empty_scans % 3

                if mode == 0:

                    scroll_x = width * 0.78
                    scroll_y = height * 0.35

                elif mode == 1:

                    scroll_x = width * 0.82
                    scroll_y = height * 0.55

                else:

                    scroll_x = width * 0.70
                    scroll_y = height * 0.45

                page.mouse.move(
                    scroll_x,
                    scroll_y,
                    steps=4
                )

                time.sleep(0.10)

                # ======================================
                # BOOST SCROLL
                # ======================================

                if (
                    empty_scans % BOOST_EVERY == 0
                ):

                    print(
                        "↳ BOOST upward scroll"
                    )

                    # Multiple wheel events tend to
                    # behave better than one giant one.
                    page.mouse.wheel(
                        0,
                        -BOOST_SCROLL
                    )

                    time.sleep(0.30)

                    page.mouse.wheel(
                        0,
                        -BOOST_SCROLL
                    )

                    time.sleep(1.2)

                else:

                    # Normal overlapping scroll
                    page.mouse.wheel(
                        0,
                        -SCROLL_UP
                    )

                    time.sleep(
                        SCROLL_WAIT
                    )

                # ======================================
                # EXTRA ESCAPE
                # ======================================

                # Close menus/tooltips that might
                # interfere with wheel scrolling.
                page.keyboard.press("Escape")

                # ======================================
                # MAX SEARCH LIMIT
                # ======================================

                if empty_scans >= MAX_EMPTY_SCANS:

                    print(
                        "\n80 consecutive scans found "
                        "no outgoing messages."
                    )

                    print(
                        "Stopping rather than looping "
                        "forever."
                    )

                    break

    except KeyboardInterrupt:

        print(
            "\n\nSTOPPED MANUALLY."
        )

    except Exception as e:

        print(
            "\nUnexpected error:"
        )

        print(e)

    # ==================================================
    # FINISHED
    # ==================================================

    print("\n====================================")
    print(" FINISHED")
    print("====================================")

    print(
        f"Total messages unsent: {deleted}"
    )

    input(
        "\nPress ENTER to close..."
    )

    browser.close()