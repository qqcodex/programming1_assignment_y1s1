from random import randint #for selling minerals later
import json #to save or load game data


player = {} #create an empty dictionary to store player information (position, inventory etc.)
game_map = [] #representing game world map
fog = [] #tracking which map areas are visible

MAP_WIDTH = 0
MAP_HEIGHT = 0

TURNS_PER_DAY = 20 #maximum number of turns a player gets bfr day ends
WIN_GP = 500 #amount of GP to win this game
HIGHSCORE = "highscores.json" #file to store scores
highscoreMax = 5 #no. of highscores to keep

minerals = ['copper', 'silver', 'gold'] #list of ALL mineral types
mineral_names = {'C': 'copper', 'S': 'silver', 'G': 'gold'} #dictionary where key represents symbol and value represents mineral type
pickaxe_price = [50, 150] #cost to upgrade pickaxe from lvl1  to 2(50) and lvl2 to 3(150)

prices = {} #map mineral name to a range of price(min, max) they could be sold for
prices['copper'] = (1, 3) #copper sells for random gp from 1 to 3
prices['silver'] = (5, 8) #silver sells for random gp from 5 to 8
prices['gold'] = (10, 18) #gold sells for random gp from 10 to 18

# This function loads a map structure (a nested list) from a file
# It also updates MAP_WIDTH and MAP_HEIGHT
def load_map(filename, map_struct):
    map_file = open(filename, 'r')
    #access global variables
    global MAP_WIDTH
    global MAP_HEIGHT

    #clear any existing data in map_struct
    map_struct.clear()

    # TODO: Add your map loading code here
    for line in map_file: #read each line in map file one by one to transfer into map structure
        row = list(line.rstrip('\n'))  #convert line to list of characters(e.g ("#####") → ['#', '#', '#', '#', '#']) and removing newline at the end
        if row: #only append non-empty rows
            map_struct.append(row)

    MAP_WIDTH = len(map_struct[0]) #number of columns in the first row
    MAP_HEIGHT = len(map_struct) #number of rows

    map_file.close()

# This function clears the fog of war at the 3x3 square around the player
#fog grid filled with '?', clear_fog(fog, player) copies real tiles from game_map into fog to stop showing '?'
def clear_fog(fog, player):
    #x = column index, y = row index
    x,y = player['x'],player['y'] #let these be current coordinates of player

    #check all adjacent cells in a 3x3 grid around player
    #dy and dx are small offsets to visit neighbouring cells
    for dy in [-1,0,1]: #vertical offset(row change) (-1=above, 0=same row, 1=below) and u read map from top to bottom
        for dx in [-1,0,1]: #horizontal offset(col change)(-1=left, 0=same, 1=right), read map left to right
            #calculate neighbour coordinates
            newX = x + dx #new column index
            newY = y + dy #new row index

            #check if coordinates are within map boundaries
            if (0 <= newY < len(fog)) and (0 <= newX < len(fog[newY])):
                fog[newY][newX] = game_map[newY][newX] #fog displays only revealed tiles, replacing '?'
    return

def initialize_game(game_map, fog, player):
    # initialize map
    load_map("level1.txt", game_map)

    fog.clear() #clear any existing fog data
    for row in range(MAP_HEIGHT):
        fog.append(['?'] * MAP_WIDTH) #for every "row" add a new row filled with "?"

    # TODO: initialize player
    #   You will probably add other entries into the player dictionary
    player['x'] = 0 #starting X position (col)
    player['y'] = 0 #starting Y position (row)
    #later when teleport using portal, game moves player to portal coordinates below
    player['portal_x'] = None #no portal at the start
    player['portal_y'] = None #no portal at the start
    player['copper'] = 0 #copper inventory count
    player['silver'] = 0 #silver inventory count
    player['gold'] = 0 #gold inventory count
    player['GP'] = 0 #currency at the start
    player['day'] = 1 #current day starts with '1'
    player['steps'] = 0 #number of steps taken
    player['turns'] = TURNS_PER_DAY #defined as '20' at the start
    player['capacity'] = 10 #max mineral player can carry initially
    player['pickaxe_level'] = 1 #mining ability (1=copper, 2=silver, 3=gold)

    clear_fog(fog, player) #reveal starting area around player
    return True #return success flag

# This function draws the entire map, covered by the fog
def draw_map(game_map, fog, player):
    #print the top border of the map (+----+)
    print(f"\n+{'-' * MAP_WIDTH}+")

    for y in range(MAP_HEIGHT): #iterate through each row
        row_chars = [] #stores characters for current row

        for x in range(MAP_WIDTH): #iterate through each col
            if x == player['x'] and y == player['y']: #to draw player at ONE CELL that is player's pos
                currentlabel= 'M' #'M' represents player current position when player input for map

            # portal marker only visible if portal exists (coordinates not None), current tile is portal location, tile revealed (cannot be '?' in fog)
            # dict.get(key) is to get a value of key from player dict
            elif (player.get('portal_x') is not None and player.get('portal_y') is not None and
                  x == player['portal_x'] and y == player['portal_y'] and #current tile is portal coordinates
                  fog[y][x] != '?'): #coordinates x and y must be revealed already in fog by clear_fog
                currentlabel = 'P'
            else:
                currentlabel = fog[y][x]  # actual revealed char or '?' based on the fog map
            row_chars.append(currentlabel) #appened for printing later
        # left/right borders
        print("|" + "".join(row_chars) + "|")  #since row_chars is a list of strings, need to join together for THAT row
    # print bottom border and match top border
    print(f"+{'-' * MAP_WIDTH}+")

# This function draws the 3x3 viewport
def draw_view(game_map, fog, player):
    px, py = player['x'], player['y'] #current col position, current row position(vertical)
    #print top border
    print("+---+")
    #vertical loop: process rows above, at, and below player(for 3x3 grid)
    for dy in (-1, 0, 1):
        row_chars = [] #stores character for current row
        for dx in (-1, 0, 1):
            newX = px + dx #new column index
            newY = py + dy #new row index

            #center position of player
            if dy == 0 and dx == 0:
                currentlabel = 'M' #show player marker

            elif (0 <= newY < len(fog)) and (0 <= newX < len(fog[newY])): #check for valid map coordinates
                currentlabel = fog[newY][newX]  # Shows '?' for hidden areas
            else:
                currentlabel = '#' #show edge of map, out of boundary
            row_chars.append(currentlabel) #add character to current row

        print("|" + "".join(row_chars) + "|") #join characters for that row with no spaces
    print("+---+") #print bottom bordert which same as tops


# This function shows the information for the player
def show_information(player):
    ore_names = {1: "copper", 2: "silver", 3: "gold"} #map pickaxe level to mineral types
    px, py = player.get('portal_x'), player.get('portal_y') #get portal coordinate from player dict
    portal_txt = f"({px}, {py})" if px is not None and py is not None else "(not placed)" #display portal coordinates
    lvl = player.get('pickaxe_level', 1) #get from players dict, default 1
    load_now = player.get('copper',0) + player.get('silver',0) + player.get('gold',0)
    cap = player.get('capacity',10) #get carrying capacity with default 10 if not found

    print("\n----- Player Information -----") #print info header
    print(f"Name: {player.get('name','Miner')}") #get name of player from dict, else default to Miner
    print(f"Portal position: {portal_txt}") #determine earlier from dict
    print(f"Pickaxe level: {lvl} ({ore_names.get(lvl,'copper')})") #print pickaxe level and its capability
    print("------------------------------") #print separator
    print(f"Load: {load_now} / {cap}") #print current load vs max load
    print("------------------------------") #print separator
    print(f"GP: {player.get('GP',0)}") #print currency, defaults to 0
    print(f"Steps taken: {player.get('steps',0)}")
    print("------------------------------") #print separator

# This function saves the game
def save_game(game_map, fog, player):
    #value is determined by converting list to a string for map and fog
    data = {"map": ["".join(row) for row in game_map], "fog": ["".join(row) for row in fog], "player": player}

    #write data to file using automatic file handling (no need close)
    with open("savegame.json", "w") as f:
        json.dump(data, f) #serialize data to JSON format
    print("Game saved.") #confirming save completion
    return

# This function loads the game
def load_game(game_map, fog, player):
    global MAP_WIDTH, MAP_HEIGHT
    try:
        with open("savegame.json", "r") as f: #read saved file using automatic file handling
            data = json.load(f) #deserialize JSON into python dict

        game_map.clear() #clear existing data
        for s in data["map"]: #for each string
            game_map.append(list(s)) #convert from string to list back
        fog.clear() #clear any existing fog data
        for s in data["fog"]: #for each string
            fog.append(list(s)) #convert string to list back
        player.clear() #reset player dictionary
        player.update(data["player"]) #apply saved attributes

        #update map size
        MAP_HEIGHT = len(game_map) #number of rows
        MAP_WIDTH = len(game_map[0]) if MAP_HEIGHT > 0 else 0 #length of first row
        return True, "Game loaded."
    except FileNotFoundError: #handle missing saved file
        return False, "No saved game found. Please start a new game first."

# ---------------- Movement / Portal ----------------
def move_player(player, direction, game_map, fog):
    x, y = player['x'], player['y'] #current player position
    dx = dy = 0 #not offsets by default
    #determining offset values
    if direction == 'W':
        dy = -1 #(moves up, decrease y coordinate by one)
    elif direction == 'A':
        dx = -1 #(moves left, decrease x coordinate by one )
    elif direction == 'S':
        dy = 1 #(moves down, increase y by one)
    elif direction == 'D':
        dx = 1 #(moves right, increase x by one)

    nx, ny = x + dx, y + dy #new coordinates after taking initial position add with offsets

    # bounds check (turn -1 even if blocked)
    if not (0 <= nx < MAP_WIDTH and 0 <= ny < MAP_HEIGHT): #if out of map bounds
        player['turns'] -= 1 #deduct turn value from the dict
        return False, "You cannot move past the edge of the map."

    tile = game_map[ny][nx] #get target tile type
    #calculate current inventory hold
    load_now = player.get('copper',0) + player.get('silver',0) + player.get('gold',0)
    cap = player.get('capacity',10) #max carrying capacity in the bag

    # town tile ('T')
    if tile == 'T': #entrance/exit
        player['x'], player['y'] = nx, ny #update players coordinates
        player['steps'] += 1 #number of steps taken counter
        player['turns'] -= 1 #deduct turn
        clear_fog(fog, player) #reveal cell and remove "?"
        return True, "You return to town."

    # handle mineral tiles
    if tile in ('C','S','G'):
        if load_now >= cap: #check if inventory can accommodate or full
            player['turns'] -= 1 #deduct turn even if fail to add inventory due to no space
            return False, "You can't carry any more, so you can't go that way."
        # check pickaxe level
        if tile == 'C':
            need_lvl = 1
        elif tile == 'S':
            need_lvl = 2
        elif tile == 'G':
            need_lvl = 3
        if player.get('pickaxe_level',1) < need_lvl: #see if current level can mine higher level minerals
            player['turns'] -= 1
            return False, f"Your pickaxe can't mine {mineral_names[tile]} yet." #dict lookup

        #determine mineral yield, randomised
        qty = {'C': randint(1,5), 'S': randint(1,3), 'G': randint(1,2)}[tile]
        #calculate how much can carry
        free = cap - load_now #get available inventory space
        take = min(qty, free)
        name = mineral_names[tile]

        #update player inventory
        player[name] = player.get(name,0) + take
        #remove mined resources from map
        game_map[ny][nx] = ' '
        #update player position and stats
        player['x'], player['y'] = nx, ny
        player['steps'] += 1 #number of steps counter
        player['turns'] -= 1 #deduct a turn
        clear_fog(fog, player) #reveal 3x3 grid contents, as fog uses game_map reference
        if take < qty: #if still can carry in inventory
            return True, f"You mined {qty} piece(s) of {name}.\n...but you can only carry {take} more piece(s)!"
        else: #inventory full
            return True, f"You mined {take} piece(s) of {name}."

    # handle empty tile
    player['x'], player['y'] = nx, ny
    player['steps'] += 1
    player['turns'] -= 1
    clear_fog(fog, player)
    return True, "Moved successfully."

def sell_all_ore(player):
    #initialise total earnings
    total = 0
    #process each type of mineral
    for m in minerals:
        count = player.get(m, 0) #retrieve current count of mineral
        if count > 0: #if there is presence of this mineral
            minPrice, maxPrice = prices[m] #reads min, max amt that mineral can be sold at
            randomUnitprice = randint(minPrice,maxPrice) #generate random sell price per unit
            #calculate total amt gained for this mineral (unit cost x number of mineral in inventory)
            gainedbyMineral = count * randomUnitprice
            total += gainedbyMineral
            print(f"You sell {count} {m} ore for {gainedbyMineral} GP.") #print transaction details
            player[m] = 0 #empty this mineral since u have sold it to gain GP, inventory resets to 0
    player['GP'] += total #update GP in dict
    print(f"You now have {player['GP']} GP!") #print summary

def use_portal(player): #return to town
    player['portal_x'], player['portal_y'] = player['x'], player['y'] #portal position is current position bcs u will be using it
    print("------------------------------------------------------")
    print("You place your portal stone here and zap back to town.")

    # find town tile('T') coordinates
    tx, ty = 0, 0
    for row in range(MAP_HEIGHT): #scan each row (vertical)
        for col in range(MAP_WIDTH): #scan each col (horizontal)
            if game_map[row][col] == 'T':  # Found town tile
                tx, ty = col, row
            break #exit inner loop
        else:
            continue #continue outer loop if T not found
        break #exit loop if 'T' found
    player['x'], player['y'] = tx, ty #change player position to town position

    #if u use portal, u auto sell mineral carried in inventory
    sell_all_ore(player) #sell mineral, update GP

    player['day'] += 1 #reset stats(turns,steps) but new day starts
    player['turns'] = TURNS_PER_DAY #resets to full turn amt of 20

    #check win conditions by having enough GP
    if player['GP'] >= WIN_GP:
        print("------------------------------------------------------")
        print(f"Woo-hoo! Well done, {player['name']}, you have {player['GP']} GP!")
        print("You now have enough to retire and play video games every day.")
        print(f"And it only took you {player['day']} days and {player['steps']} steps! You win!")
        print("------------------------------------------------------")
        return 'main' #return to main menu
    #if game not won, game not over, go back in town state
    return 'town'

# ---------------- validate ----------------
def get_choice(prompt, valid):
    while True:
        cmd = input(prompt).strip().upper() #normalize input
        if cmd in valid: #accept only allowed cmds
            return cmd
        else:
            print(f"Invalid choice. Choose from: {', '.join(valid)}")

def load_highscores():
    try:
        with open(HIGHSCORE, 'r') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []  # Return empty list if no file exists or it's corrupt

def save_highscores(scores):
    with open(HIGHSCORE, 'w') as f:
        json.dump(scores, f, indent=2)  # Save with pretty formatting

def get_sort_key(score):
    return (score['days'], score['steps'], -score['gp'])

def add_highscore(player):
    """Add current player's score and maintain top 5"""
    scores = load_highscores()

    # Create new score entry
    new_score = {
        'name': player['name'],
        'days': player['day'],
        'steps': player['steps'],
        'gp': player['GP']
    }

    scores.append(new_score)
    scores.sort(key=get_sort_key)  # Sort using our key function
    scores = scores[:highscoreMax]  # Keep only top 5
    save_highscores(scores)


def show_highscores():
    """Display the top 5 high scores in a formatted table"""
    scores = load_highscores()

    print("\n=== TOP MINERS OF SUNDROP MOUNTAIN ===")
    print(f"{'Rank':<5} {'Name':<10} {'Days':<5} {'Steps':<7} {'GP':<6}")
    print("-" * 40)  # Header separator

    # Print each score with ranking
    for rank, score in enumerate(scores, 1):
        print(f"{rank:<5} {score['name']:<10} {score['days']:<5} "
              f"{score['steps']:<7} {score['gp']:<6}")

    print("=" * 40)  # Footer separator

def show_main_menu():
    print()
    print("--- Main Menu ----")
    print("(N)ew game")
    print("(L)oad saved game")
    print("(H)igh scores")
    print("(Q)uit")
    print("------------------")

def show_town_menu():
    print(f"\nDAY {player['day']}")
    print("----- Sundrop Town -----")
    print("(B)uy stuff")
    print("See Player (I)nformation")
    print("See Mine (M)ap")
    print("(E)nter mine")
    print("Sa(V)e game")
    print("(Q)uit to main menu")
    print("------------------------")

#--------------------------- MAIN GAME ---------------------------
game_state = 'main' #default
print("---------------- Welcome to Sundrop Caves! ----------------")
print("You spent all your money to get the deed to a mine, a small")
print("  backpack, a simple pickaxe and a magical portal stone.")
print()
print("How quickly can you get the 500 GP you need to retire")
print("  and live happily ever after?")
print("-----------------------------------------------------------")

# TODO: The game!
refresh_town_menu = True #forces town menu to redraw
skip_one_town_input = False #skips next input


def show_mine_screen():
    line = "-" * 55
    print(line) #print dashed separator
    print(f"DAY {player['day']}".center(55)) #centered day label
    print(line) #print dashed separator

    print(f"DAY {player['day']}") #print 2nd day label
    #show 3x3 grid around player
    draw_view(game_map, fog, player)

    # show current status
    load_now = player.get('copper', 0) + player.get('silver', 0) + player.get('gold', 0)
    print(f"Turns left: {player['turns']}   Load: {load_now}/{player['capacity']}   Steps: {player['steps']}")
    print("(WASD) to move") #print instructions to move
    print("(M)ap, (I)nformation, (P)ortal, (Q)uit to main menu") #print action

#MAIN GAME LOOP
while True:
    #MAIN MENU PAGE - N , L , H, Q

    if game_state == 'main':
        show_main_menu() #show main menu options
        choice = get_choice("Your choice? ", {'N','L','H', 'Q'}) #trims spaces, make into uppercase and re-prompts invalid input

        if choice == 'N': #new game selected
            #get player name or default to "Miner"
            player['name'] = input("Greetings, miner! What is your name? ").strip().title() or "Miner"

            #start game if successful
            if initialize_game(game_map, fog, player):
                print(f"Pleased to meet you, {player['name']}. Welcome to Sundrop Town!")

                game_state = 'town'
                refresh_town_menu = True  #force menu refresh
                continue #next loop start

        elif choice == 'L': #load game selected
            success, message = load_game(game_map, fog, player) #attempt to load game
            print(message)
            if success:
                game_state = 'town'
                refresh_town_menu = True  # show DAY menu right away
                continue
        elif choice == 'H':
            show_highscores()
            continue

        elif choice == 'Q': #quit game selected
            print("Goodbye!")
            break #exit game

        else: #invalid option selected
            print("Invalid choice. Please try again.")

    #TOWN MENU - B, I, M, E, V, Q
    elif game_state == 'town':
        if refresh_town_menu:
            show_town_menu() #display town menu
            refresh_town_menu = False #Reset flag

        #skip input
        if skip_one_town_input:
            skip_one_town_input = False
            continue

        choice = get_choice("Your choice? ", {'B', 'I', 'M', 'E', 'V', 'Q'}) #valid town commands only

        if choice == 'B': #if player wan buy smtg
            while True:
                upgradeCapcost = player['capacity'] * 2
                upgradedCap = player['capacity'] + 2

                if player['pickaxe_level'] < 3:
                    next_lvl = player['pickaxe_level'] + 1
                    if next_lvl == 2:
                        mined_name = "silver ore"
                    else:
                        mined_name = "gold ore"
                    px_price = pickaxe_price[player['pickaxe_level'] - 1]  #get price from list and since index of list starts with 0 need to -1
                    pickaxe_line = f"(P)ickaxe upgrade to Level {next_lvl} to mine {mined_name} for {px_price} GP"
                else:
                    pickaxe_line = "(P)ickaxe is already at max level (3)"

                #display shop menu
                print("\n----------------------- Shop Menu -------------------------")
                print(pickaxe_line)
                print(f"(B)ackpack upgrade to carry {upgradedCap} items for {upgradeCapcost} GP")
                print("(L)eave shop")
                print("-----------------------------------------------------------")
                print(f"GP: {player['GP']}") #show current GP player has
                print("-----------------------------------------------------------")

                #get player choice at the shop
                shop_choice = get_choice("Your choice? ", {'P', 'B', 'L'}) #shop choice resricted to 3 only

                if shop_choice == 'P':
                    if player['pickaxe_level'] >= 3:
                        print("Your pickaxe is already at max level.")
                        continue #skips rest of the loops

                    #get cost to upgrade pickaxe
                    px_price = pickaxe_price[player['pickaxe_level'] - 1]

                    if player['GP'] < px_price: #check if can buy
                        print("Not enough GP!")
                        continue #skips the rest of the loop

                    player['GP'] -= px_price #since enough GP, can upgrade so u deduct how much it costed to upgrade
                    player['pickaxe_level'] += 1 #increase pickaxe level

                    if player['pickaxe_level'] == 2:
                        mineral = "silver"
                    elif player['pickaxe_level'] == 3:
                        mineral = "gold"
                    print(f"Congratulations! You can now mine {mineral}!")

                    # show updated status immediately
                    print(f"(Status) Pickaxe level: {player['pickaxe_level']} | GP: {player['GP']}")

                elif shop_choice == 'B':
                    cap_price = player['capacity'] * 2  # recompute in case it changed
                    if player['GP'] < cap_price: #verify if enough to upgrade capacity
                        print("Not enough GP!")
                        continue
                    player['GP'] -= cap_price #deduct cost
                    player['capacity'] += 2 #inc capacity
                    print(f"Congratulations! You can now carry {player['capacity']} items!")
                    # show updated status immediately
                    print(f"(Status) Capacity: {player['capacity']} | GP: {player['GP']}")

                elif shop_choice == 'L':
                    print("Leaving shop...")
                    break #exit loop

                else:
                    print("Invalid choice.")

        elif choice == 'I': #if selected to display player info
            show_information(player)
            refresh_town_menu = True  # force the town menu to show next #force menu redraw next cycle
            continue #skip

        elif choice == 'M': #display FULL MAP
            draw_map(game_map, fog, player)
            refresh_town_menu = True  # same behavior as the spec
            continue

        elif choice == 'E':
            # If a portal has been placed, you re-enter the mine at that portal
            if player.get('portal_x') is not None and player.get('portal_y') is not None:
                player['x'], player['y'] = player['portal_x'], player['portal_y'] #teleport to portal location
            else:
                # First time / no portal yet: appear at town (0,0)
                player['x'], player['y'] = 0, 0
            game_state = 'mine' #transition to mine state

        elif choice == 'V': #save as JSON
            save_game(game_map, fog, player)
            refresh_town_menu = True  # show the DAY menu next loop
            skip_one_town_input = True
            continue

        elif choice == 'Q': #quit the game
            game_state = 'main' #return to main menu


        else: #invalid input
            print("Invalid choice. Please try again.")

        if player.get('GP', 0) >= WIN_GP: #check if enough GP to win (>= target GP)
            add_highscore(player)
            print(f"\nCongratulations {player['name']}! You've earned {player['GP']} GP!")
            print(f"You won in {player.get('day', 1)} days and {player.get('steps', 0)} steps!")
            game_state = 'main' #return to main menu

    #MINE STATE
    elif game_state == 'mine':
        show_mine_screen() #SHOW MINE ui
        action = get_choice("Action? ", {'W', 'A', 'S', 'D', 'M', 'I', 'P', 'Q'})

        if action in ['W', 'A', 'S', 'D']: #movement commands
            # Attempt to move/mine
            success, message = move_player(player, action, game_map, fog)
            print(message)

            # If backpack full AND last turn used
            if "can't carry any more" in message and player['turns'] <= 0:
                print("You are exhausted.")
                game_state = use_portal(player) #return to town
                continue

            # If last turn used (even if not full)
            if player['turns'] <= 0:
                print("You are exhausted.")
                game_state = use_portal(player) #return to town
                continue

            # Otherwise, keep going in the mine
            show_mine_screen() #show mining map
            continue

        elif action == 'M': #view full mining map
            draw_map(game_map, fog, player) #complete map
            show_mine_screen() #minew view
            continue

        elif action == 'I':
            show_information(player) #show player stats
            show_mine_screen() #mine view
            continue

        elif action == 'P':
            game_state = use_portal(player) #return to town

        elif action == 'Q': #go to main menu
            game_state = 'main'

        else: #invalid input
            print("Invalid action. Please try again.")
