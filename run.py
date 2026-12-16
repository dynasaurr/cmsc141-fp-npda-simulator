from npda import NPDA, State    # imports the NPDA and State classes from npda.py


# ----------------------------------------------------------------
# HOW TO USE AT THE DEFENSE:

# 1. Change the states, rules, final states, and mode below to match your problem
# 2. Change input_string
# 3. python run.py

# setNext(read, stackTop, nextState, push)
#   read     : input symbol, or "e" for epsilon
#   stackTop : symbol that is popped
#   push     : list of symbols to push, FIRST ITEM = NEW TOP, [] = pop only
# ----------------------------------------------------------------


if __name__ == "__main__":     # makes sure the examples run only when this file is executed directly

    # ---------- EXAMPLE 1: L = { 0^n 1^n | n >= 1 }, accept by final state ----------

    # create states
    stateNames = ["q0", "q1", "qf"]                # creates a list containing the state names
    states = [State(name) for name in stateNames]  # creates a State object for every name

    # shortcut lookup
    s = {state.name: state for state in states}    # creates a dictionary to access states easily, like s["q0"]

    # q0: push X for every 0
    s["q0"].setNext("0", "Z0", "q0", ["X", "Z0"])  # reads 0, replaces Z0 with XZ0, and stays in q0
    s["q0"].setNext("0", "X", "q0", ["X", "X"])    # reads another 0, replaces X with XX, and stays in q0

    # q0 -> q1: read first 1 and pop X
    s["q0"].setNext("1", "X", "q1", [])            # reads the first 1, removes X, and moves to q1

    # q1: pop X for every succeeding 1
    s["q1"].setNext("1", "X", "q1", [])            # reads another 1, removes X, and stays in q1

    # q1 -> qf: accept when only Z0 remains
    s["q1"].setNext("e", "Z0", "qf", ["Z0"])       # uses epsilon to move to qf without consuming input

    # initialize NPDA
    npda = NPDA(                                      # creates the first NPDA
        states=states,                                # provides all the states
        finalStates=["qf"],                           # identifies qf as the accepting state
        sigma=["0", "1"],                             # defines 0 and 1 as valid input symbols
        mode="final"                                  # accepts when the machine reaches a final state
    )

    # run NPDA on input
    input_string = "0011"                            # sets the input string to be tested
    npda.deltaHat(input_string, printing=True)       # runs the NPDA and displays its computation path


    # ---------- EXAMPLE 2 (nondeterministic): even palindromes ww^R ----------

    # the NPDA GUESSES where the middle is using the epsilon moves of q0

    stateNames2 = ["q0", "q1", "qf"]                # creates the names of the second NPDA's states
    states2 = [State(name) for name in stateNames2] # creates State objects for the second NPDA
    t = {state.name: state for state in states2}    # creates a dictionary for accessing these states

    # q0: push X for 0 and Y for 1
    for sym, marker in [("0", "X"), ("1", "Y")]:    # pairs each input symbol with its stack marker
        t["q0"].setNext(sym, "Z0", "q0", [marker, "Z0"])  # pushes the matching marker when Z0 is on top

        for top in ["X", "Y"]:                      # checks both possible existing stack markers
            t["q0"].setNext(sym, top, "q0", [marker, top])  # pushes the new marker while preserving the old top

    # q0 -> q1: guess that the middle is here (epsilon, stack stays the same)
    for top in ["Z0", "X", "Y"]:                    # checks every possible stack top
        t["q0"].setNext("e", top, "q1", [top])      # guesses the middle and moves to q1 without changing the stack

    # q1: pop when the input matches the top of the stack
    t["q1"].setNext("0", "X", "q1", [])             # reads 0 and removes X if they match
    t["q1"].setNext("1", "Y", "q1", [])             # reads 1 and removes Y if they match
    t["q1"].setNext("e", "Z0", "qf", ["Z0"])        # moves to qf when only Z0 remains

    print("\n" + "=" * 40 + "\n")                   # prints a separator between examples

    npda2 = NPDA(states2, ["qf"], ["0", "1"], mode="final")  # initializes the second NPDA
    npda2.deltaHat("0110", printing=True)           # tests whether 0110 is an even-length palindrome


    # ---------- EXAMPLE 3: P2 = {0^n 1^m 0^n | m,n > 0} ----------

    stateNames3 = ["q0", "q1", "q2", "qf"]          # creates the names of the third NPDA's states
    states3 = [State(name) for name in stateNames3] # creates State objects for the third NPDA
    u = {state.name: state for state in states3}    # creates a dictionary for accessing these states

    # q0: push X for every initial 0
    u["q0"].setNext("0", "Z0", "q0", ["X", "Z0"])   # reads the first 0 and pushes X above Z0
    u["q0"].setNext("0", "X", "q0", ["X", "X"])     # reads succeeding 0s and pushes another X

    # q0 -> q1: read the first 1, preserve X
    u["q0"].setNext("1", "X", "q1", ["X"])          # reads the first 1, moves to q1, and keeps X on the stack

    # q1: read succeeding 1s, stack stays unchanged
    u["q1"].setNext("1", "X", "q1", ["X"])          # reads another 1 and preserves X

    # q1 -> q2: read the first final 0 and pop X
    u["q1"].setNext("0", "X", "q2", [])             # reads the first final 0, removes X, and moves to q2

    # q2: pop X for every succeeding final 0
    u["q2"].setNext("0", "X", "q2", [])             # reads another 0 and removes another X

    # q2 -> qf: accept when only Z0 remains
    u["q2"].setNext("e", "Z0", "qf", ["Z0"])        # uses epsilon to move to the final state when all Xs are removed

    # Initialize P2
    print("\n" + "=" * 40 + "\n")                   # prints a separator between examples

    npda3 = NPDA(states3, ["qf"], ["0", "1"], mode="final")  # initializes the third NPDA

    # Test valid input
    npda3.deltaHat("001100", printing=True)         # tests the input 001100