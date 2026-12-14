from collections.abc import Iterator
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Lock, Thread
from urllib.parse import parse_qs


class _Server(ThreadingHTTPServer):
    confirm_booking: bool
    bookings: set[str]
    bookings_lock: Lock


class _Handler(BaseHTTPRequestHandler):
    server: _Server

    def do_GET(self) -> None:
        if self.path == "/courses":
            self._respond(
                200,
                """
                <article data-name="Yoga" data-date="2030-01-07"
                         data-time="10:00" data-location="Studio A">
                  <a href="/course/yoga">Yoga</a>
                </article>
                """,
            )
        elif self.path == "/course/yoga":
            self._respond(
                200,
                """
                <form action="/book" method="post">
                  <label for="participant">Participant</label>
                  <select id="participant" name="participant">
                    <option>Alex</option>
                    <option>Sam</option>
                  </select>
                  <button type="submit">Book</button>
                </form>
                """,
            )
        elif self.path == "/bookings":
            with self.server.bookings_lock:
                body = "".join(
                    f"<p>{participant}: Yoga, 2030-01-07, 10:00, Studio A</p>"
                    for participant in sorted(self.server.bookings)
                )
            self._respond(200, body)
        else:
            self._respond(404, "Not found")

    def do_POST(self) -> None:
        if self.path != "/book":
            self._respond(404, "Not found")
            return
        length = int(self.headers.get("Content-Length", "0"))
        data = parse_qs(self.rfile.read(length).decode("utf-8"))
        participant = data.get("participant", [])
        if participant not in (["Alex"], ["Sam"]):
            self._respond(400, "Invalid participant")
            return
        with self.server.bookings_lock:
            self.server.bookings.add(participant[0])
        if self.server.confirm_booking:
            self._respond(200, f'<p role="status">Booking confirmed for {participant[0]}</p>')
        else:
            self._respond(200, "<p>Request received</p>")

    def _respond(self, status: int, body: str) -> None:
        content = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

@contextmanager
def simulated_site(*, confirm_booking: bool = True) -> Iterator[str]:
    server = _Server(("127.0.0.1", 0), _Handler)
    server.confirm_booking = confirm_booking
    server.bookings = set()
    server.bookings_lock = Lock()
    thread = Thread(target=server.serve_forever)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}"
    finally:
        server.shutdown()
        server.server_close()
        thread.join()
