from collections import deque
import copy

EPS = "e"          # epsilon (read nothing)
MAX_STACK = 200    # safety cap so epsilon-loops that keep pushing will stop

# ------------------ STATE CLASS ------------------

# represents elements of Q
class State:
    def __init__(self, name):
        self.name = name
        # state remembers its own name
        # key: (inputSymbol, stackTop)
        # value: LIST of (nextStateName, pushList)
        # it is a LIST because an NPDA may have MANY choices for the same key
        self.next = {}

    # add one rule to the state
    # setNext("0", "Z0", "q0", ["0", "Z0"]) means:
    # if I read 0 and the top of the stack is Z0, pop Z0, push Z0 then 0 (so 0 is on top), go to q0
    def setNext(self, readSymbol, stackTop, nextState, push):
        """
        readSymbol: input symbol, or "e" for an epsilon move
        stackTop: symbol that is popped from the stack
        nextState: string (name of next state)
        push: list of symbols to push, FIRST ITEM BECOMES THE NEW TOP. [] = pop only
        """
        key = (readSymbol, stackTop)

        # no "nondeterministic" error here (unlike the DTM):
        # an NPDA is ALLOWED to have many rules for the same key
        self.next.setdefault(key, []).append((nextState, list(push)))

    # given the input symbol and the stack top, return ALL possible moves
    # no rule = empty list = that branch dies
    def delta(self, readSymbol, stackTop):
        """Return the list of (nextStateName, pushList) for the given key."""
        return self.next.get((readSymbol, stackTop), [])


# ------------------ NPDA CLASS ------------------
class NPDA:
    def __init__(self, states, finalStates, sigma, mode="final"):
        """
        states: list of State objects (first one is the start state)
        finalStates: list of final state names
        sigma: list of input alphabet symbols
        mode: "final" = accept by final state, "empty" = accept by empty stack
        """
        self.sigma = sigma                       # allowed input symbols
        self.mode = mode
        self.initialStack = "Z0"                 # Z0 starts at the top of the stack

        # deepcopy so changing the original states later won't affect the NPDA
        states = copy.deepcopy(states)
        self.q = {s.name: s for s in states}     # state lookup (self.q["q0"] -> State object)
        self.f = set(finalStates)                # accepting states
        self.startState = states[0].name

        self.checkRules()

    # (optional) prints an error message if a rule uses a wrong symbol / unknown state
    def checkRules(self):
        for name, st in self.q.items():
            for (sym, top), moves in st.next.items():
                if sym != EPS and sym not in self.sigma:
                    print(f"[error] {name}: symbol '{sym}' is not in sigma")
                for (nxt, push) in moves:
                    if nxt not in self.q:
                        print(f"[error] {name}: next state '{nxt}' does not exist")

# ------------------ HELPERS ------------------

    def showStack(self, stack):
        # stack is stored TOP FIRST, so it prints exactly how you would write it
        return "".join(stack) if stack else "e"

    def showRule(self, state, sym, top, nxt, push):
        return f"delta({state}, {sym}, {top}) = ({nxt}, {self.showStack(push)})"

# ------------------ DELTA HAT FUNCTION ------------------

    def deltaHat(self, inputString, printing=True):
        """
        Runs the NPDA on the input string.
        Tries ALL choices (breadth-first), one configuration = (state, position, stack).
        Returns True if ANY path accepts, False otherwise.
        """

        # start: start state, nothing read yet, stack = [Z0]
        start = (self.startState, 0, (self.initialStack,))
        parent = {start: None}       # config -> (previous config, rule used)  (to rebuild the path)
        queue = deque([start])
        accepted = None

        while queue:
            config = queue.popleft()
            state, pos, stack = config

            # this is where acceptance is decided
            # the whole input must be read first
            if pos == len(inputString):
                if self.mode == "final" and state in self.f:
                    accepted = config
                    break
                if self.mode == "empty" and len(stack) == 0:
                    accepted = config
                    break

            # empty stack = the NPDA is stuck, this branch dies
            if len(stack) == 0:
                continue

            top = stack[0]
            rest = stack[1:]
            stateObj = self.q[state]

            # collect every possible move from this configuration
            moves = []

            # (1) epsilon moves: do not read any input
            for (nxt, push) in stateObj.delta(EPS, top):
                moves.append((nxt, pos, push, EPS))

            # (2) normal moves: read the next input symbol
            if pos < len(inputString):
                sym = inputString[pos]
                for (nxt, push) in stateObj.delta(sym, top):
                    moves.append((nxt, pos + 1, push, sym))

            # each move creates a NEW configuration (this is the "branching" of nondeterminism)
            for (nxt, newPos, push, sym) in moves:
                newStack = tuple(push) + rest       # pop the top, push the new symbols
                if len(newStack) > MAX_STACK:
                    continue
                newConfig = (nxt, newPos, newStack)
                if newConfig not in parent:         # skip configurations already seen
                    rule = self.showRule(state, sym, top, nxt, push)
                    parent[newConfig] = (config, rule)
                    queue.append(newConfig)

        if printing:
            self.printResult(inputString, parent, accepted)

        return accepted is not None

# ------------------ PRINTING ------------------

    def printResult(self, inputString, parent, accepted):
        print(f"Input: {inputString if inputString else 'e'}   (accept by {self.mode})")
        print(f"Configurations explored: {len(parent)}")
        print("-" * 40)

        if accepted is None:
            print("NO accepting path found")
            print("REJECTED")
            return

        # walk backwards from the accepting configuration to the start
        path = []
        c = accepted
        while c is not None:
            path.append(c)
            link = parent[c]
            c = link[0] if link else None
        path.reverse()

        print("Accepting path  (state, remaining input, stack with TOP FIRST)")
        for i, (state, pos, stack) in enumerate(path):
            remaining = inputString[pos:] if inputString[pos:] else "e"
            if i == 0:
                print(f"Start : ({state}, {remaining}, {self.showStack(stack)})")
            else:
                rule = parent[path[i]][1]
                print(f"Step {i}: ({state}, {remaining}, {self.showStack(stack)})   via {rule}")
        print("-" * 40)
        print("ACCEPTED")
