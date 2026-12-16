from collections import deque    # imports deque, which works like a queue
import copy                      # imports copy to duplicate objects

EPS = "e"          # represents epsilon (a move without reading input)
MAX_STACK = 200    # limits stack size to prevent excessive growth


# ------------------ STATE CLASS ------------------

# represents elements of Q
class State:                                      # creates a class representing an NPDA state
    def __init__(self, name):                     # runs whenever a new state is created
        self.name = name                          # saves the name of the state
        # state remembers its own name
        # key: (inputSymbol, stackTop)
        # value: LIST of (nextStateName, pushList)
        # it is a LIST because an NPDA may have MANY choices for the same key
        self.next = {}                            # stores all transition rules in a dictionary

    # add one rule to the state
    # setNext("0", "Z0", "q0", ["0", "Z0"]) means:
    # if I read 0 and the top of the stack is Z0, pop Z0, push Z0 then 0 (so 0 is on top), go to q0
    def setNext(self, readSymbol, stackTop, nextState, push):  # defines how to add a transition
        """
        readSymbol: input symbol, or "e" for an epsilon move
        stackTop: symbol that is popped from the stack
        nextState: string (name of next state)
        push: list of symbols to push, FIRST ITEM BECOMES THE NEW TOP. [] = pop only
        """
        key = (readSymbol, stackTop)               # combines the input and stack top into one key

        # no "nondeterministic" error here (unlike the DTM):
        # an NPDA is ALLOWED to have many rules for the same key
        self.next.setdefault(key, []).append((nextState, list(push)))  # creates a list if needed and adds the transition

    # given the input symbol and the stack top, return ALL possible moves
    # no rule = empty list = that branch dies
    def delta(self, readSymbol, stackTop):         # retrieves all possible transitions for the given conditions
        """Return the list of (nextStateName, pushList) for the given key."""
        return self.next.get((readSymbol, stackTop), [])  # returns matching moves or an empty list


# ------------------ NPDA CLASS ------------------

class NPDA:                                                # creates the main NPDA class
    def __init__(self, states, finalStates, sigma, mode="final"):  # initializes the automaton
        """
        states: list of State objects (first one is the start state)
        finalStates: list of final state names
        sigma: list of input alphabet symbols
        mode: "final" = accept by final state, "empty" = accept by empty stack
        """
        self.sigma = sigma                                 # stores the allowed input symbols
        self.mode = mode                                   # stores the acceptance method
        self.initialStack = "Z0"                           # sets Z0 as the initial stack symbol

        # deepcopy so changing the original states later won't affect the NPDA
        states = copy.deepcopy(states)                     # creates an independent copy of the states
        self.q = {s.name: s for s in states}               # creates a dictionary to access states by name
        self.f = set(finalStates)                          # stores all accepting states in a set
        self.startState = states[0].name                   # makes the first state the starting state

        self.checkRules()                                  # checks whether the transition rules are valid

    # (optional) prints an error message if a rule uses a wrong symbol / unknown state
    def checkRules(self):                                  # defines the transition validation method
        for name, st in self.q.items():                    # goes through every state
            for (sym, top), moves in st.next.items():      # goes through every transition in that state
                if sym != EPS and sym not in self.sigma:   # checks whether the input symbol is allowed
                    print(f"[error] {name}: symbol '{sym}' is not in sigma")  # displays an error for invalid symbols
                for (nxt, push) in moves:                  # checks every possible move under the key
                    if nxt not in self.q:                  # checks whether the destination state exists
                        print(f"[error] {name}: next state '{nxt}' does not exist")  # displays an error if missing


# ------------------ HELPERS ------------------

    def showStack(self, stack):                            # receives the current stack
        # stack is stored TOP FIRST, so it prints exactly how you would write it
        return "".join(stack) if stack else "e"            # combines stack symbols or displays e if empty

    def showRule(self, state, sym, top, nxt, push):        # receives the details of a transition
        return f"delta({state}, {sym}, {top}) = ({nxt}, {self.showStack(push)})"  # formats the transition as readable text


# ------------------ DELTA HAT FUNCTION ------------------

    def deltaHat(self, inputString, printing=True):        # runs the NPDA using the given input
        """
        Runs the NPDA on the input string.
        Tries ALL choices (breadth-first), one configuration = (state, position, stack).
        Returns True if ANY path accepts, False otherwise.
        """

        # start: start state, nothing read yet, stack = [Z0]
        start = (self.startState, 0, (self.initialStack,)) # creates the initial configuration
        parent = {start: None}                             # records the previous configuration for each path
        queue = deque([start])                             # adds the initial configuration to the BFS queue
        accepted = None                                    # initially, no accepting configuration has been found

        while queue:                                       # continues while configurations remain in the queue
            config = queue.popleft()                       # removes the oldest configuration from the queue
            state, pos, stack = config                     # separates the configuration into its three components

            # this is where acceptance is decided
            # the whole input must be read first
            if pos == len(inputString):                    # checks whether the entire input has been consumed
                if self.mode == "final" and state in self.f:  # checks acceptance by final state
                    accepted = config                      # saves the accepting configuration
                    break                                  # stops searching because an accepting path was found
                if self.mode == "empty" and len(stack) == 0:  # checks acceptance by empty stack
                    accepted = config                      # saves the accepting configuration
                    break                                  # stops searching because an accepting path was found

            # empty stack = the NPDA is stuck, this branch dies
            if len(stack) == 0:                            # checks whether the stack is empty
                continue                                   # skips this branch because no more moves are possible

            top = stack[0]                                 # gets the top symbol of the stack
            rest = stack[1:]                               # stores everything underneath the top symbol
            stateObj = self.q[state]                       # retrieves the current State object

            # collect every possible move from this configuration
            moves = []                                     # creates an empty list for all available transitions

            # (1) epsilon moves: do not read any input
            for (nxt, push) in stateObj.delta(EPS, top):   # retrieves all available epsilon transitions
                moves.append((nxt, pos, push, EPS))        # adds the move without changing the input position

            # (2) normal moves: read the next input symbol
            if pos < len(inputString):                     # checks whether unread input remains
                sym = inputString[pos]                     # gets the next input symbol
                for (nxt, push) in stateObj.delta(sym, top): # retrieves all matching normal transitions
                    moves.append((nxt, pos + 1, push, sym))  # adds the move and advances the input position

            # each move creates a NEW configuration (this is the "branching" of nondeterminism)
            for (nxt, newPos, push, sym) in moves:         # processes every possible transition
                newStack = tuple(push) + rest              # removes the old top and adds the new stack symbols
                if len(newStack) > MAX_STACK:              # checks whether the new stack exceeds the limit
                    continue                               # skips the move if the stack is too large
                newConfig = (nxt, newPos, newStack)        # creates the resulting configuration
                if newConfig not in parent:                # checks whether this configuration was already discovered
                    rule = self.showRule(state, sym, top, nxt, push)  # creates a readable description of the transition
                    parent[newConfig] = (config, rule)     # records the previous configuration and transition rule
                    queue.append(newConfig)                # adds the new configuration to the BFS queue

        if printing:                                       # checks whether result printing is enabled
            self.printResult(inputString, parent, accepted)  # displays the simulation result and accepting path

        return accepted is not None                        # returns True if accepted, otherwise False


# ------------------ PRINTING ------------------

    def printResult(self, inputString, parent, accepted):  # defines how simulation results are displayed
        print(f"Input: {inputString if inputString else 'e'}   (accept by {self.mode})")  # displays the input and acceptance mode
        print(f"Configurations explored: {len(parent)}")   # displays the number of discovered configurations
        print("-" * 40)                                    # prints a separator line

        if accepted is None:                               # checks whether no accepting path was found
            print("NO accepting path found")               # displays that no successful path exists
            print("REJECTED")                              # displays the rejection result
            return                                         # exits the method

        # walk backwards from the accepting configuration to the start
        path = []                                          # creates an empty list to store the successful path
        c = accepted                                       # starts from the accepting configuration
        while c is not None:                               # continues until the initial configuration is reached
            path.append(c)                                 # adds the current configuration to the path
            link = parent[c]                               # retrieves the previous configuration and transition rule
            c = link[0] if link else None                  # moves backward to the previous configuration
        path.reverse()                                     # reverses the path to display it from start to finish

        print("Accepting path  (state, remaining input, stack with TOP FIRST)")  # displays the path information
        for i, (state, pos, stack) in enumerate(path):     # goes through every configuration in the successful path
            remaining = inputString[pos:] if inputString[pos:] else "e"  # gets the unread input or displays e
            if i == 0:                                     # checks whether this is the initial configuration
                print(f"Start : ({state}, {remaining}, {self.showStack(stack)})")  # displays the starting configuration
            else:                                          # handles all configurations after the starting one
                rule = parent[path[i]][1]                  # retrieves the transition rule used to reach this configuration
                print(f"Step {i}: ({state}, {remaining}, {self.showStack(stack)})   via {rule}")  # displays the step and transition
        print("-" * 40)                                    # prints a separator line
        print("ACCEPTED")                                  # displays the final acceptance result