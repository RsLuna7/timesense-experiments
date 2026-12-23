"""File mailbox client."""
import json
import sys
import time
import uuid
from pathlib import Path


def request(*args):
    box = Path(__file__).resolve().parent / '.machine'
    path = box / uuid.uuid4().hex
    path.write_text(json.dumps(args), encoding='utf8')
    path.rename(path.with_suffix('.req'))
    reply = path.with_suffix('.reply')
    for _ in range(500):
        try:
            ok, message = json.loads(reply.read_bytes())
            reply.unlink()
            if not ok:
                sys.exit(message)
            print(message)
            return
        except FileNotFoundError:
            time.sleep(.02)
    sys.exit('机器未回应')


if __name__ == '__main__':
    args = sys.argv[1:]
    if args not in (['status'], ['cancel']) and not (len(args)==2 and args[0]=='submit'):
        sys.exit('machine.py submit <编号> | status | cancel')
    request(*args)
