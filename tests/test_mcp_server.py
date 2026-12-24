def test_mcp_server_module_imports_without_starting_transport():
    from aiplf import mcp_server

    assert mcp_server.mcp is not None
    assert mcp_server.service is not None
