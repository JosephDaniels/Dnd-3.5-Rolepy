import random

VALID_DICE = [2, 3, 4, 6, 8, 10, 12, 16, 20, 24, 30, 100, 1000]

"""
This script is an extension of the random module that lets you invoke
specific dice and then re-roll them.

It's basically to clean up some code in other modules, it was intended
for use with the Rolepy system, which is a DnD 3.5 system that uses
Discord for interfacing and interacting with the players.

With the new update, it now has the ability to roll d10s in the WoD system.
"""


def parse_dice_command(command_line, debug = False):  ## for example rolld6 or roll2d6
    '''
Rolls multiple dice, and then adds a modifier on at the end.

I plan on making another command for magic missiles that adds the modifier
on EVERY dice roll. Not sure what to call that one yet.

    '''
    if debug == True:
        print("received '%s' dice command string." % command_line)
    command_line = command_line.replace("!roll", "", 1)  ## Remove leading exclamation and roll command
    command_line = command_line.strip() ## Removes whitespace
    if debug == True:
        print("command looks like '%s' after removing '!roll'." % command_line)
    num_dice, rest_of_line = command_line.split('d')  ## Splits number dice and dice type
    dice_total = 0
    dice_results = []
    if '+' in rest_of_line:
        modifier_type = +1
        dice_type, modifier = rest_of_line.split('+')
    elif '-' in command_line:
        modifier_type = -1
        dice_type, modifier = rest_of_line.split('-')
    else:  # modifier equals zero if none specified
        modifier_type = ""
        modifier = 0
        dice_type = rest_of_line
    # convert the parsed parts into numbers, etc.
    if num_dice == "":
        num_dice = 1
    else:
        num_dice = int(num_dice)
    dice_type, modifier = int(dice_type), int(modifier)
    ## Do all of the actual dice rolls
    for dice in range(num_dice):
        dice_results.append(rolld(dice_type))
    if modifier_type == "":
        modifier = +0
    else:
        modifier = modifier_type * modifier
    if sum(dice_results) + modifier <= 0:
        dice_total = 1
    elif sum(dice_results) + modifier >= 1:
        dice_total = sum(dice_results) + modifier  ## add results together

    ## Formatting the modifier as feedback to the player
    if modifier_type == +1:
        modifier = "+" + str(modifier)
    elif modifier_type == -1:
        modifier = str(modifier)
    else:  # modifier type is ""
        modifier = ""
    dice_type = "d" + str(dice_type)  ## add the d back in
    return dice_total, num_dice, dice_results, dice_type, modifier


def coinflip():
    result = random.randint(1, 2)
    if result == 1:
        return ("Heads")
    elif result == 2:
        return ("Tails")


def rock_paper_scissors():
    dice_result = random.randint(1, 3)
    if (dice_result == 1):
        response = "Rock"
    elif (dice_result == 2):
        response = "Paper"
    elif (dice_result == 3):
        response = "Scissors"
    return response


def rolld(n):
    if not n in VALID_DICE:
        raise ValueError("tried to roll a invalid dice. I'm crashing now lol")
    else:
        return random.randint(1, n)


def roll_with_advantage():
    """ Rolls two twenty sided dice and returns the higher number.
     Used for DnD 5E."""
    low_roll, high_roll = 0, 0
    roll_1, roll_2 = random.randint(1, 20), random.randint(1, 20)
    if roll_1 >= roll_2:
        low_roll, high_roll = roll_2, roll_1
    elif roll_2 > roll_1:
        low_roll, high_roll = roll_1, roll_2
    return low_roll, high_roll


def roll_with_disadvantage():
    """ Rolls two twenty sided dice and returns the higher number.
     Used for DnD 5E."""
    low_roll, high_roll = 0, 0
    roll_1, roll_2 = random.randint(1, 20), random.randint(1, 20)
    if roll_1 <= roll_2:
        low_roll, high_roll = roll_1, roll_2
    elif roll_2 < roll_1:
        low_roll, high_roll = roll_2, roll_1
    return low_roll, high_roll


def roll_wod_dice(dice_pool, eight_again=False, nine_again=False):
    """ Takes a dice roll command and returns a completed message. """
    success_values = [8, 9, 10]
    successes = 0
    rolled_dice = []
    bonus_dice = 0  # Special variable holding dice to be re-rolled
    rerolls = 0  # The resulting rerolls that occurred

    for dice in range(dice_pool):  # for each dice in the dice pool
        dice_result = random.randint(1, 10)  # roll a dice
        rolled_dice.append(dice_result)  # save that dice result
        if dice_result in success_values:  ## Rolled 8, 9 or 10
            successes += 1  ## Gains a success
            if dice_result == 10:
                bonus_dice += 1
            elif eight_again == True:  ## any success gives a bonus dice
                bonus_dice += 1
            elif (nine_again == True) and (dice_result >= 9):
                bonus_dice += 1

    while bonus_dice > 0:
        dice_result = random.randint(1, 10)
        rolled_dice.append(dice_result)
        if dice_result in success_values:  ## Rolled 8, 9 or 10
            successes += 1
            if dice_result == 10:
                bonus_dice += 1
            elif eight_again == True:  ## any success gives a bonus dice
                bonus_dice += 1
            elif (nine_again == True) and (dice_result >= 9):
                bonus_dice += 1
        bonus_dice -= 1
        rerolls += 1

    return rolled_dice, successes, rerolls

def roll_stats():
    stats = []
    rolls_detail = []

    for _ in range(6):
        rolls = sorted([random.randint(1, 6) for _ in range(4)])
        total = sum(rolls[1:])  # drop lowest
        stats.append(total)
        rolls_detail.append(rolls)

    return stats, rolls_detail

def test_1():  # testing advantage and disadvantage rolls
    low_roll, high_roll = roll_with_advantage()
    print("Rolled with advantage! Rolled %s! (low roll was %s)" % (high_roll, low_roll))
    low_roll, high_roll = roll_with_disadvantage()
    print("Rolled with disadvantage! Rolled %s! (high roll was %s)" % (low_roll, high_roll))


def test_2():
    command = "roll3d8"
    print(parse_dice_command(command))


def test_3():
    dice_pool = 10
    print(roll_wod_dice(dice_pool))

def test_4():
    ## WE need both !rolld20 and !roll d20 to work
    this_command = "!roll1d20"
    print (parse_dice_command(this_command, debug = True))
    this_command = "!roll 1d20"
    print (parse_dice_command(this_command, debug=True))

def test_5():
    string = "a b c"
    print(string.strip())


if __name__ == "__main__":
    test_5()
