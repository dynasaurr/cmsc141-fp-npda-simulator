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
    stateNames = ["q0", "q1", "q2"]
    states = [State(name) for name in stateNames]

    # shortcut lookup
    s = {state.name: state for state in states}     # s["q0"]

    # q0: push a 0 for every 0 that is read
    s["q0"].setNext("0", "Z0", "q0", ["0", "Z0"])   # first 0: keep Z0, put 0 on top
    s["q0"].setNext("0", "0",  "q0", ["0", "0"])    # more 0s: keep stacking

    # q0 -> q1: first 1 is read, pop one 0
    s["q0"].setNext("1", "0",  "q1", [])

    # q1: pop one 0 for every 1 that is read
    s["q1"].setNext("1", "0",  "q1", [])

    # q1 -> q2: only Z0 is left, so the number of 0s equals the number of 1s
    s["q1"].setNext("e", "Z0", "q2", ["Z0"])        # epsilon move

    # initialize NPDA
    npda = NPDA(
        states=states,
        finalStates=["q2"],
        sigma=["0", "1"],
        mode="final"            # use "empty" for acceptance by empty stack
    )

    # run NPDA on input
    input_string = "0011"
    npda.deltaHat(input_string, printing=True)

    # ---------- EXAMPLE 2 (nondeterministic): even palindromes w w^R ----------
    # the NPDA GUESSES where the middle is using the epsilon moves of q0

    stateNames2 = ["q0", "q1", "q2"]
    states2 = [State(name) for name in stateNames2]
    t = {state.name: state for state in states2}

    # q0: push everything that is read
    for sym in ["0", "1"]:
        t["q0"].setNext(sym, "Z0", "q0", [sym, "Z0"])
        for top in ["0", "1"]:
            t["q0"].setNext(sym, top, "q0", [sym, top])

    # q0 -> q1: guess that the middle is here (epsilon, stack stays the same)
    for top in ["Z0", "0", "1"]:
        t["q0"].setNext("e", top, "q1", [top])

    # q1: pop when the input matches the top of the stack
    t["q1"].setNext("0", "0", "q1", [])
    t["q1"].setNext("1", "1", "q1", [])
    t["q1"].setNext("e", "Z0", "q2", ["Z0"])

    print("\n" + "=" * 40 + "\n")
    npda2 = NPDA(states2, ["q2"], ["0", "1"], mode="final")
    npda2.deltaHat("0110", printing=True)
