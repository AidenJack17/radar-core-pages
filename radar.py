import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from core.build import build

ROOT = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description="RADAR Core 정적 대시보드")
    parser.add_argument("command", nargs="?", choices=("build", "serve", "collect-ulsan"), default="serve")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    try:
        if args.command == "collect-ulsan":
            from projects.ulsan.press import collect

            added, skipped, output = collect(ROOT)
            print(f"울산시 보도자료 신규 {added}건 · 중복 제외 {skipped}건", flush=True)
            print(f"생성 완료: {output}", flush=True)
            return
        print(f"생성 완료: {build(ROOT)}", flush=True)
        if args.command == "serve":
            handler = partial(SimpleHTTPRequestHandler, directory=str(ROOT / "web"))
            with ThreadingHTTPServer(("127.0.0.1", args.port), handler) as server:
                print(f"http://127.0.0.1:{server.server_port}/  (종료: Ctrl+C)", flush=True)
                server.serve_forever()
    except (ValueError, TypeError, KeyError, AttributeError, OSError) as error:
        parser.exit(1, f"실행 실패: {error}\n")
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
