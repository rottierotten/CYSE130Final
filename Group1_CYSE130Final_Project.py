#CYSE130Final Project
# group 1


from datetime import datetime #for audit_log

AUDIT_LOG_FILE = "audit_log.txt"
SAVE_FILE = "save_game.txt"
KEYPAD_CODE = "409"

# Game state variables
focus = 10
stealth = 10
trust = 0
inventory = []

has_keypad_clue = False
has_yard_timing = False
helped_laundry = False
solved_keypad = False
crossed_yard = False
current_room = "cell_block"


# Reset game state before starting a new playthrough
def reset_game():
    global focus, stealth, trust, inventory
    global has_keypad_clue, has_yard_timing, helped_laundry, solved_keypad, crossed_yard, current_room

    focus = 10
    stealth = 10
    trust = 0
    inventory = []

    has_keypad_clue = False
    has_yard_timing = False
    helped_laundry = False
    solved_keypad = False
    crossed_yard = False
    current_room = "cell_block"


# Write a timestamped security event to audit_log.txt
def log_event(message):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(AUDIT_LOG_FILE, "a") as log_file:
        log_file.write(f"[{timestamp}] {message}\n")


# Display the player's current inventory
def show_inventory():
    print("\n--- Inventory ---")
    if len(inventory) == 0:
        print("Your inventory is empty.")
    else:
        for item in inventory:
            print("-", item)


# Add an item to inventory if not already there
def add_item(item):
    if item not in inventory:
        inventory.append(item)
        print(f"Added '{item}' to your inventory.")
        log_event(f"Item collected: {item}")


# Use and remove an item from inventory
def use_item(item):
    if item in inventory:
        inventory.remove(item)
        log_event(f"Item used: {item}")
        return True
    return False


# Save current progress to a plain text file
def save_game():
    with open(SAVE_FILE, "w") as file:
        file.write(current_room + "\n")
        file.write(f"{focus},{stealth},{trust}\n")
        file.write(f"{has_keypad_clue},{has_yard_timing},{helped_laundry},{solved_keypad},{crossed_yard}\n")
        file.write(",".join(inventory) + "\n")
    print("Game saved!")
    log_event(f"Game saved in room: {current_room}")


# Load progress and run a basic tamper check on the save file
def load_game():
    global focus, stealth, trust, inventory
    global has_keypad_clue, has_yard_timing, helped_laundry, solved_keypad, crossed_yard, current_room

    valid_rooms = ["cell_block", "laundry_room", "guard_hallway", "courtyard", "exit_gate"]
    valid_items = ["Note Scrap", "Wrench", "Keycard", "Towel", "Gate Pass"]

    try:
        with open(SAVE_FILE, "r") as file:
            lines = [line.strip() for line in file.readlines()]

        # Basic tamper check: verify line count and room name
        if len(lines) != 4 or lines[0] not in valid_rooms:
            print("Save file looks tampered with or corrupted! Load canceled.")
            log_event("Tamper check failed on save file.")
            return False

        stats = lines[1].split(",")
        flags = lines[2].split(",")
        if len(stats) != 3 or len(flags) != 5:
            print("Save file data is incomplete or tampered with! Load canceled.")
            log_event("Tamper check failed on save stats/flags.")
            return False

        loaded_focus = int(stats[0])
        loaded_stealth = int(stats[1])
        loaded_trust = int(stats[2])

        loaded_items = []
        if lines[3] != "":
            for item in lines[3].split(","):
                if item not in valid_items:
                    print("Unknown item in save file (possible tampering)! Load canceled.")
                    log_event("Tamper check failed on save inventory.")
                    return False
                loaded_items.append(item)

        current_room = lines[0]
        focus = loaded_focus
        stealth = loaded_stealth
        trust = loaded_trust
        has_keypad_clue = flags[0] == "True"
        has_yard_timing = flags[1] == "True"
        helped_laundry = flags[2] == "True"
        solved_keypad = flags[3] == "True"
        crossed_yard = flags[4] == "True"
        inventory = loaded_items

        print("Game loaded safely!")
        log_event(f"Game loaded into room: {current_room}")
        return True

    except FileNotFoundError:
        print("No save file found.")
        return False
    except ValueError:
        print("Save file has invalid numbers (possible tampering)! Load canceled.")
        log_event("Tamper check failed due to bad number format.")
        return False


# Safely get a number choice; supports 'inv' for inventory and 'save' mid-game
def get_choice(prompt, max_choice):
    while True:
        print(f"\n{prompt}")
        print("(Type 'inv' for inventory or 'save' to save game)")
        user_input = input("Enter choice: ").strip().lower()

        if user_input == "inv":
            show_inventory()
            continue
        elif user_input == "save":
            save_game()
            continue

        try:
            choice = int(user_input)
            if 1 <= choice <= max_choice:
                return choice
            else:
                print(f"Please enter a number from 1 to {max_choice}.")
        except ValueError:
            print("Invalid input. Please enter a number.")
            log_event(f"Invalid input entered: {user_input}")


# Location 1: Cell Block
def cell_block():
    global current_room, has_keypad_clue, trust
    current_room = "cell_block"
    print("\n--- Cell Block ---")
    print("Your cell door clicks open during a quiet maintenance check.")
    print("1. Talk to Cellmate and take Note Scrap")
    print("2. Head to Laundry Room")

    choice = get_choice("What do you do?", 2)
    if choice == 1:
        has_keypad_clue = True
        trust += 1
        add_item("Note Scrap")
        print(f"Cellmate whispers: 'The keypad code up ahead is {KEYPAD_CODE}.'")
        log_event("Talked to Cellmate and got keypad clue.")
        return "laundry_room"
    else:
        return "laundry_room"


# Location 2: Laundry Room
def laundry_room():
    global current_room, helped_laundry, trust
    current_room = "laundry_room"
    print("\n--- Laundry Room ---")
    print("A Laundry Worker is sorting clothes near a cart with a Towel and Wrench.")
    print("1. Help the Laundry Worker (get Keycard)")
    print("2. Take the Towel and Wrench")
    print("3. Go to Guard Hallway")

    choice = get_choice("What do you do?", 3)
    if choice == 1:
        helped_laundry = True
        trust += 2
        add_item("Keycard")
        print("Laundry Worker: 'Thanks for helping. Take this Keycard.'")
        log_event("Helped Laundry Worker.")
        return "guard_hallway"
    elif choice == 2:
        add_item("Towel")
        add_item("Wrench")
        return "guard_hallway"
    else:
        return "guard_hallway"


# Location 3: Guard Hallway (Challenge 1: Keypad Code Puzzle)
def guard_hallway():
    global current_room, solved_keypad, stealth
    current_room = "guard_hallway"
    print("\n--- Guard Hallway ---")
    print("A Night Guard watches a keypad door leading to the Courtyard.")
    print("1. Type the keypad code")
    print("2. Use Keycard")
    print("3. Use Towel distraction")

    choice = get_choice("How do you pass?", 3)
    if choice == 1:
        guess = input("Enter 3-digit code: ").strip()
        if guess == KEYPAD_CODE:
            solved_keypad = True
            print("Door unlocked!")
            log_event("Solved keypad puzzle.")
            return "courtyard"
        else:
            print("Wrong code! Try another way past.")
            log_event(f"Wrong keypad code: {guess}")
            return guard_hallway()
    elif choice == 2:
        if use_item("Keycard"):
            solved_keypad = True
            print("You unlock the door with the Keycard.")
            return "courtyard"
        else:
            print("You don't have a Keycard.")
            return guard_hallway()
    else:
        if use_item("Towel"):
            stealth += 2
            print("You toss the Towel and slip past the Night Guard.")
            return "courtyard"
        else:
            print("You don't have a Towel.")
            return guard_hallway()


# Location 4: Courtyard (Challenge 2: Spotlight Crossing Obstacle)
def courtyard():
    global current_room, has_yard_timing, trust, crossed_yard
    current_room = "courtyard"
    print("\n--- Courtyard ---")
    print("A Yard Sweeper watches a sweeping spotlight across the yard.")
    print("1. Ask Yard Sweeper for timing")
    print("2. Cross the yard now")
    print("3. Use Wrench on side latch")

    choice = get_choice("What do you do?", 3)
    if choice == 1:
        has_yard_timing = True
        trust += 1
        add_item("Gate Pass")
        print("Yard Sweeper gives you the spotlight timing and a Gate Pass.")
        log_event("Got timing clue from Yard Sweeper.")
        crossed_yard = True
        return "exit_gate"
    elif choice == 2:
        crossed_yard = True
        print("You slip across the yard carefully.")
        return "exit_gate"
    else:
        if use_item("Wrench"):
            crossed_yard = True
            print("You loosen the latch with the Wrench and cross.")
            return "exit_gate"
        else:
            print("You don't have a Wrench.")
            return courtyard()


# Location 5: Exit Gate and 3 Endings
def exit_gate():
    global current_room
    current_room = "exit_gate"
    print("\n--- Exit Gate ---")
    print("A Gate Clerk stands by the final gate.")
    print("1. Show Gate Pass / keypad knowledge")
    print("2. Talk to Gate Clerk for help")
    print("3. Rush the gate switch")

    choice = get_choice("Final move:", 3)
    if choice == 1 and ("Gate Pass" in inventory or solved_keypad):
        print("\nENDING 1: CLEAN ESCAPE — You unlock the gate and escape quietly!")
        log_event("Ending 1: Clean Escape.")
    elif choice == 2 and (helped_laundry or has_yard_timing or trust >= 2):
        print("\nENDING 2: INSIDE-HELP ESCAPE — The Gate Clerk lets you slip out!")
        log_event("Ending 2: Inside-Help Escape.")
    else:
        print("\nENDING 3: CAUGHT AT THE LOCK — An alarm sounds before the gate opens.")
        log_event("Ending 3: Caught at the Lock.")


# Main menu loop
while True:
    print("\n=== PRISON ESCAPE ===")
    print("1. Start Game")
    print("2. Load Game")
    print("3. Save Game")
    print("4. View Inventory")
    print("5. Quit")

    menu_choice = get_choice("Choose an option:", 5)
    if menu_choice == 1:
        reset_game()
        log_event("New game started.")
        room = cell_block()
        while room != "exit_gate":
            if room == "laundry_room":
                room = laundry_room()
            elif room == "guard_hallway":
                room = guard_hallway()
            elif room == "courtyard":
                room = courtyard()
        exit_gate()
    elif menu_choice == 2:
        if load_game():
            room = current_room
            while room != "exit_gate":
                if room == "cell_block":
                    room = cell_block()
                elif room == "laundry_room":
                    room = laundry_room()
                elif room == "guard_hallway":
                    room = guard_hallway()
                elif room == "courtyard":
                    room = courtyard()
            exit_gate()
    elif menu_choice == 3:
        save_game()
    elif menu_choice == 4:
        show_inventory()
    elif menu_choice == 5:
        log_event("Player quit game.")
        print("Goodbye!")
        break
