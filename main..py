from tpc_plugin_validator.validator import Validator

import tpc_graph

validator = Validator.with_file(
    process_file_path='./CiscoISEUIAdminProcess.ini',
    prompts_file_path='./CiscoISEUIAdminPrompts.ini',
    config={},
)
a = tpc_graph.TPCGraph(validator=validator)
print(a.get_graph())
