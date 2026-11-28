import hashlib

from canon_db.sources.ufcstats import client

WALL = (client.CHALLENGE_MARKER, 'var nonce="9c9745a08fe430e2",\n    target="00";')
OLD_WALL = (client.CHALLENGE_MARKER, 'nonce="9c9745a08fe430e2"; new Array(2+1).join(\'0\')')


class Posted(Exception):
    pass


def _solve(page: str) -> dict:
    f = client.Fetcher(delay=0)
    sent = {}

    def post(url, data, timeout):
        sent.update(data, url=url)
        raise Posted

    f.session.post = post
    try:
        f.wall(page)
    except Posted:
        pass
    return sent


def test_the_wall_is_solved_whichever_way_it_writes_the_difficulty():
    for page in ("\n".join(WALL), "\n".join(OLD_WALL)):
        sent = _solve(page)
        assert sent["nonce"] == "9c9745a08fe430e2" and sent["url"] == "https://www.ufcstats.com/__c"
        assert hashlib.sha256(f"{sent['nonce']}:{sent['n']}".encode()).hexdigest().startswith("00")


def test_a_wall_it_cant_read_is_not_solved():
    assert client.Fetcher(delay=0).wall(client.CHALLENGE_MARKER) is False
