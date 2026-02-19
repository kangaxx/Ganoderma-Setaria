import json
import time
from typing import List, Dict, Any

from input_controller import InputController
from logger import get_logger

logger = get_logger('task_handler')


class TaskHandler:
    """TaskHandler parses JSON task definitions into a sequence of input actions.

    The expected JSON format:
    {
      "actions": [
         {"type": "text", "value": "hello"},
         {"type": "key", "value": "enter"},
         {"type": "mouse_move", "x": 100, "y": 200},
         {"type": "click", "button": "left", "count": 1},
         {"type": "sleep", "duration": 0.5}
      ]
    }

    This class can (a) parse and normalize the action list and (b) execute it
    when given an `InputController` instance.
    """

    def __init__(self):
        self.tasks: List[Dict[str, Any]] = []

    def add_task(self, raw_json: Any):
        """Add a raw JSON task (str or dict)."""
        seq = self.parse_actions(raw_json)
        self.tasks.append(seq)

    def get_next(self):
        """Return next parsed action sequence or None."""
        return self.tasks.pop(0) if self.tasks else None

    def parse_actions(self, raw_json: Any) -> List[Dict[str, Any]]:
        """Parse raw JSON (string or dict) and return normalized action list.

        Each action is a dict with at least a `type` key. Unknown action types
        raise ValueError.
        """
        if isinstance(raw_json, str):
            data = json.loads(raw_json)
        else:
            data = raw_json

        if data is None:
            return []

        actions = data.get('actions') if isinstance(data, dict) else data
        if actions is None:
            return []

        normalized: List[Dict[str, Any]] = []
        for a in actions:
            if not isinstance(a, dict) or 'type' not in a:
                raise ValueError('Each action must be a dict with a "type" field')
            t = a['type']
            na: Dict[str, Any] = {'type': t}
            if t == 'text':
                na['value'] = str(a.get('value', ''))
            elif t == 'key':
                na['value'] = str(a.get('value', ''))
            elif t == 'mouse_move':
                na['x'] = int(a.get('x'))
                na['y'] = int(a.get('y'))
            elif t == 'mouse_move_rel':
                na['dx'] = int(a.get('dx', 0))
                na['dy'] = int(a.get('dy', 0))
            elif t == 'click':
                na['button'] = a.get('button', 'left')
                na['count'] = int(a.get('count', 1))
            elif t == 'scroll':
                na['dx'] = int(a.get('dx', 0))
                na['dy'] = int(a.get('dy', 0))
            elif t == 'sleep':
                na['duration'] = float(a.get('duration', 0.1))
            else:
                raise ValueError(f'Unknown action type: {t}')
            normalized.append(na)

        return normalized

    def execute_sequence(self, seq: List[Dict[str, Any]], controller: InputController):
        """Execute a normalized action sequence using provided InputController.

        This method is synchronous and will perform actions one-by-one. It will
        raise RuntimeError if controller is not available.
        """
        if controller is None:
            raise RuntimeError('InputController required to execute sequence')

        for idx, op in enumerate(seq, start=1):
            t = op['type']
            logger.info('Action %d/%d: %s', idx, len(seq), op)
            try:
                if t == 'text':
                    controller.type_text(op['value'])
                elif t == 'key':
                    controller.press_key(op['value'])
                elif t == 'mouse_move':
                    controller.move_mouse(op['x'], op['y'])
                elif t == 'mouse_move_rel':
                    controller.move_mouse_relative(op['dx'], op['dy'])
                elif t == 'click':
                    controller.click(button=op.get('button', 'left'), count=op.get('count', 1))
                elif t == 'scroll':
                    controller.scroll(op.get('dx', 0), op.get('dy', 0))
                elif t == 'sleep':
                    time.sleep(op.get('duration', 0.1))
                else:
                    # should not happen due to parse validation
                    raise ValueError(f'Unhandled op type: {t}')
                logger.info('Action %d completed', idx)
            except Exception as e:
                logger.exception('Action %d failed: %s', idx, e)
