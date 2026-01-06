from tpc_plugin_parser.lexer.tokens.assignment import Assignment
from tpc_plugin_parser.lexer.tokens.fail_state import FailState
from tpc_plugin_parser.lexer.tokens.transition import Transition
from tpc_plugin_parser.lexer.utilities.token_name import TokenName
from tpc_plugin_validator.validator import Validator


class TPCGraph(object):
    __slots__ = (
        '_start_state',
        '_mermaid',
        '_states',
        '_transitions',
    )

    def __init__(self, validator: Validator):
        self._mermaid: list[str] = []
        self._mermaid.append('flowchart TD')
        transitions = validator._parser.process_file['transitions']
        self._start_state = self._populate_first_state(transitions=transitions)
        self._states: dict[str, Assignment | FailState] = self._setup_states(
            states=validator._parser.process_file['states']
        )
        self._transitions: dict[str, list[Transition]] = self._setup_transitions(
            transitions=transitions
        )
        self._process_transitions()
        self._declare_style()

    @staticmethod
    def _populate_first_state(transitions) -> str:
        for transition in transitions:
            if transition.token_name == TokenName.TRANSITION.value:
                return transition.current_state.lower()
        return ''


    def _setup_states(self, states) -> dict[str, Assignment | FailState]:
        processed_states: dict[str, Assignment | FailState] = {}
        for state in states:
            if state.token_name == TokenName.ASSIGNMENT.value:
                processed_states[state.name_normalised] = state
                self._declare_state(state=state)
                continue
            if state.token_name == TokenName.FAIL_STATE.value:
                processed_states[state.name_normalised] = state
                self._declare_fail_state(state=state)
        return processed_states

    def _declare_state(self, state: Assignment) -> None:
        declaration: str = f'{state.name_normalised}[{state.name}]'
        if state.name_normalised == self._start_state:
            declaration = f'{state.name_normalised}@{{ shape: circle, label: "{state.name}" }}'
        if state.name_normalised == 'end':
            declaration = f'{state.name.upper()}:::fin@{{ shape: stadium, label: "{state.name}" }}'
        self._mermaid.append(declaration)

    def _declare_fail_state(self, state: FailState) -> None:
        declaration: str = f'{state.name_normalised}:::error@{{ shape: stadium, label: "{state.name}" }}'
        self._mermaid.append(declaration)

    def _setup_transitions(self, transitions) -> dict[str, list[Transition]]:
        processed_transitions: dict[str, list[Transition]] = {}
        for transition in transitions:
            if transition.token_name != TokenName.TRANSITION.value:
                continue
            if transition.current_state.lower() not in processed_transitions:
                if transition.current_state.lower() not in self._states:
                    continue
                processed_transitions[transition.current_state.lower()] = []
            processed_transitions[transition.current_state.lower()].append(transition)
        return processed_transitions

    def _process_transitions(self):
        for transition_name in self._transitions:
            self._mermaid.append(f'{transition_name} --> {transition_name}matches{{Matches}}:::decision')
            for transition in self._transitions[transition_name]:
                next_state = transition.next_state.lower()
                if self._states[next_state.lower()].token_name == TokenName.FAIL_STATE.value:
                    self._mermaid.append(f'{transition_name}matches --> | {transition.condition} | {self._states[next_state.lower()].name_normalised}:::error@{{ shape: stadium, label: "{self._states[next_state.lower()].name}" }}')
                    continue
                if transition.next_state.lower() == 'end':
                    next_state = 'END'
                self._mermaid.append(f'{transition_name}matches --> | {transition.condition} | {next_state}')

    def _declare_style(self):
        self._mermaid.append('classDef default fill:blue,stroke:black,stroke-width:5px,color:white;')
        self._mermaid.append('classDef decision fill:yellow,color:black')
        self._mermaid.append('classDef error fill:red,color:white')
        self._mermaid.append('classDef fin fill:green')

    def get_graph(self) -> str:
        return '\n'.join(self._mermaid)
