# NPDA Simulator

A Python implementation of a **Nondeterministic Pushdown Automaton (NPDA)** for CMSC 141. The project provides a reusable NPDA implementation and sample machines that demonstrate stack operations, epsilon transitions, and nondeterministic computation.

## Requirements

- Python 3.9 or later
- No external Python packages are required

## Running the Program

Open a terminal and run:

```bash
python run.py
```

The script runs two example NPDAs:

1. A machine for \(L_1 = \{0^n1^n \mid n \geq 1\}\), accepting by final state.
2. A nondeterministic machine for even-length binary palindromes, \(L_2 = \{ww^R \mid w \in \{0,1\}^+\}\), accepting by final state.

The input strings are currently set in `run.py` (`0011` for the first example and `0110` for the second). Change those values to test other strings.

## Implementation Overview

### `State` class

Each state stores its transition rules in a dictionary.

```python
state.setNext(readSymbol, stackTop, nextState, push)
```

Arguments:

| Argument | Description |
|---|---|
| `readSymbol` | Input symbol to consume, or `"e"` for an epsilon transition |
| `stackTop` | Stack symbol that the transition pops |
| `nextState` | Name of the destination state |
| `push` | List of symbols to push after popping the top symbol |

The **first item** in `push` becomes the new top of the stack. Use an empty list (`[]`) to pop the top without pushing a replacement.

An NPDA can have multiple transitions for the same input symbol and stack top. The implementation stores all such possible moves.

### `NPDA` class

```python
npda = NPDA(states, finalStates, sigma, mode="final")
```

| Parameter | Description |
|---|---|
| `states` | List of `State` objects. The first state is the start state. |
| `finalStates` | Names of the accepting states. |
| `sigma` | List of valid input alphabet symbols. |
| `mode` | `"final"` for acceptance by final state, or `"empty"` for acceptance by empty stack. |

The initial stack contains the symbol `Z0`.

The implementation deep-copies the supplied states, builds a state lookup table, and checks transition rules for input symbols and destination states. Rule-checking issues are printed as warnings.

### `deltaHat` method

```python
npda.deltaHat(inputString, printing=True)
```

This method simulates the NPDA and returns:

- `True` if at least one computation path accepts the input.
- `False` if no accepting path is found.

It uses **breadth-first search (BFS)** to explore the possible configurations. A configuration consists of:

```text
(state, input position, stack)
```

For each configuration, the simulator considers both epsilon transitions (which consume no input) and transitions that consume the next input symbol. Previously visited configurations are skipped to avoid repeating the same computation.

When `printing=True`, the simulator displays the number of configurations explored and, if accepted, an accepting computation path showing the state, remaining input, stack, and transition rule used.

## Stack and Epsilon Conventions

- `Z0` is the initial stack symbol.
- The stack is stored and displayed **top first**.
- `"e"` represents epsilon: it consumes no input.
- `[]` means pop the current stack top without pushing another symbol.
- The first element of a push list becomes the new stack top.

The simulator also defines `MAX_STACK = 200` as a safety limit. A transition that would produce a stack longer than this limit is not explored. This helps prevent unbounded stack growth from epsilon-transition loops.

## Example Machines

### 1. Equal numbers of zeros followed by ones

The first example recognizes:

\[
L_1 = \{0^n1^n \mid n \geq 1\}
\]

The machine pushes one `0` onto the stack for every input `0`. When it begins reading `1`s, it pops one `0` for each `1`. Once only `Z0` remains, it takes an epsilon transition to the final state. The input is accepted only if all input symbols have been consumed.

Examples:

| Input | Result |
|---|---|
| `0011` | Accepted |
| `000111` | Accepted |
| `001` | Rejected |
| `011` | Rejected |

### 2. Even-length binary palindromes

The second example recognizes:

\[
L_2 = \{ww^R \mid w \in \{0,1\}^+\}
\]

The machine pushes the first half of the input onto the stack. It uses a nondeterministic epsilon transition to guess when the first half ends. It then reads the remaining input, matching each symbol against and popping the stack top. It reaches the final state when the stack returns to `Z0`.

Examples:

| Input | Result |
|---|---|
| `0110` | Accepted |
| `1001` | Accepted |
| `0101` | Rejected |
| `0010` | Rejected |

This example recognizes **even-length, nonempty** binary palindromes; it does not include odd-length palindromes or the empty string.

## Customizing the NPDA

To define another machine:

1. Create the states using `State(name)`.
2. Add transition rules using `setNext(...)`.
3. Set the final-state names and input alphabet.
4. Initialize the NPDA with the desired acceptance mode.
5. Call `deltaHat(...)` with the input string.

For example:

```python
from npda import NPDA, State

states = [State("q0"), State("q1")]

states[0].setNext("0", "Z0", "q1", [])

npda = NPDA(
    states=states,
    finalStates=["q1"],
    sigma=["0", "1"],
    mode="final"
)

result = npda.deltaHat("0")
print(result)
```

Adapt the states and transition rules to the language your machine is intended to recognize.

## Limitations and Notes

- The simulator explores nondeterministic branches using BFS.
- The first state in the `states` list is used as the start state.
- The initial stack symbol is fixed as `Z0`.
- The stack-growth safety limit is fixed by `MAX_STACK` in `npda.py`.
- The current `run.py` contains two predefined examples; it is not an interactive input program.
- The simulator prints transition-rule validation warnings, but does not automatically repair invalid rules.

## Academic Context

**Course:** CMSC 141  
**Project:** Final Project – Nondeterministic Pushdown Automaton (NPDA) Simulator  

**Project Members:**
- Mae Maricar R. Yap
- Nicole Ashley R. Dy
