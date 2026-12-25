"""All new scenes of long video 2, by name. See long/wide.py."""
import importlib
for m in ('person','inside','deep'):
    try:q=importlib.import_module('long.sink.'+m);globals().update({k:v for k,v in vars(q).items() if k.endswith('_') and not k.startswith('_')})
    except ModuleNotFoundError as e:
        if 'long.sink' not in str(e):raise
