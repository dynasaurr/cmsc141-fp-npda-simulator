from npda import NPDA, State

# ----------------------------------------------------------------
# HOW TO USE AT THE DEFENSE:
#   1. Change the states, rules, final states, and mode below to match your problem
#   2. Change input_string
#   3. python run.py
#
# setNext(read, stackTop, nextState, push)
#   read     : input symbol, or "e" for epsilon
#   stackTop : symbol that is popped
#   push     : list of symbols to push, FIRST ITEM = NEW TOP, [] = pop only
# ----------------------------------------------------------------

if __name__ == "__main__":

    # ---------- EXAMPLE: L = { 0^n 1^n | n >= 1 }, accept by final state ----------

    # create states
    stateNames = ["q0", "q1", "qf"]
    states = [State(name) for name in stateNames]

    # shortcut lookup
    s = {state.name: state for state in states}     # s["q0"]

    # q0: push X for every 0
    s["q0"].setNext("0", "Z0", "q0", ["X", "Z0"])
    s["q0"].setNext("0", "X", "q0", ["X", "X"])

    # q0 -> q1: read first 1 and pop X
    s["q0"].setNext("1", "X", "q1", [])

    # q1: pop X for every succeeding 1
    s["q1"].setNext("1", "X", "q1", [])

    # q1 -> q2: accept when only Z0 remains
    s["q1"].setNext("e", "Z0", "qf", ["Z0"])

    # initialize NPDA
    npda = NPDA(
        states=states,
        finalStates=["qf"],
        sigma=["0", "1"],
        mode="final"            # use "empty" for acceptance by empty stack
    )

    # run NPDA on input
    input_string = "0011"
    npda.deltaHat(input_string, printing=True)

    # ---------- EXAMPLE 2 (nondeterministic): even palindromes w w^R ----------
    # the NPDA GUESSES where the middle is using the epsilon moves of q0

    stateNames2 = ["q0", "q1", "qf"]
    states2 = [State(name) for name in stateNames2]
    t = {state.name: state for state in states2}

    # q0: push X for 0 and Y for 1
    for sym, marker in [("0", "X"), ("1", "Y")]:
        t["q0"].setNext(sym, "Z0", "q0", [marker, "Z0"])

        for top in ["X", "Y"]:
            t["q0"].setNext(sym, top, "q0", [marker, top])

    # q0 -> q1: guess that the middle is here (epsilon, stack stays the same)
    for top in ["Z0", "X", "Y"]:
        t["q0"].setNext("e", top, "q1", [top])

    # q1: pop when the input matches the top of the stack
    t["q1"].setNext("0", "X", "q1", [])
    t["q1"].setNext("1", "Y", "q1", [])
    t["q1"].setNext("e", "Z0", "qf", ["Z0"])

    print("\n" + "=" * 40 + "\n")
    npda2 = NPDA(states2, ["qf"], ["0", "1"], mode="final")
    npda2.deltaHat("0110", printing=True)


# ---------- EXAMPLE 3: P2 = {0^n 1^m 0^n | m,n > 0} ----------

    stateNames3 = ["q0", "q1", "q2", "qf"]
    states3 = [State(name) for name in stateNames3]
    u = {state.name: state for state in states3}

    # q0: push X for every initial 0
    u["q0"].setNext("0", "Z0", "q0", ["X", "Z0"])
    u["q0"].setNext("0", "X", "q0", ["X", "X"])

    # q0 -> q1: read the first 1, preserve X
    u["q0"].setNext("1", "X", "q1", ["X"])

    # q1: read succeeding 1s, stack stays unchanged
    u["q1"].setNext("1", "X", "q1", ["X"])

    # q1 -> q2: read the first final 0 and pop X
    u["q1"].setNext("0", "X", "q2", [])

    # q2: pop X for every succeeding final 0
    u["q2"].setNext("0", "X", "q2", [])

    # q2 -> qf: accept when only Z0 remains
    u["q2"].setNext("e", "Z0", "qf", ["Z0"])

    # Initialize P2
    print("\n" + "=" * 40 + "\n")
    npda3 = NPDA(states3, ["qf"], ["0", "1"], mode="final")

    # Test valid input
    npda3.deltaHat("001100", printing=True)

