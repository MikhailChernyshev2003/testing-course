import pytest
import threading
import time
import uvicorn
from playwright.sync_api import sync_playwright


class ServerThread(threading.Thread):
    def __init__(self, app, host="127.0.0.1", port=8765):
        super().__init__()
        self.app = app
        self.host = host
        self.port = port
        self.server = None
        self.daemon = True
        
    def run(self):
        config = uvicorn.Config(
            self.app, 
            host=self.host, 
            port=self.port, 
            log_level="error"
        )
        self.server = uvicorn.Server(config)
        self.server.run()
    
    def stop(self):
        if self.server:
            self.server.should_exit = True


@pytest.fixture(scope="session")
def app_server():
    from src.api import init_app
    app = init_app(":memory:")
    
    server = ServerThread(app, port=8765)
    server.start()
    time.sleep(1)
    
    yield "http://127.0.0.1:8765"
    
    server.stop()


@pytest.fixture(scope="session")
def browser_context(app_server):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(base_url=app_server)
        yield context
        context.close()
        browser.close()


@pytest.fixture
def page(browser_context, app_server):
    page = browser_context.new_page()
    page.set_default_timeout(10000)
    yield page
    page.close()
