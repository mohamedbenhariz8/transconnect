from mcp.server.mcpserver.exceptions import ToolError


def enregistrer(serializer):
    if not serializer.is_valid():
        details = "; ".join(f"{champ} : {' '.join(str(m) for m in messages)}" for champ, messages in serializer.errors.items())
        raise ToolError(f"Donnees refusees - {details}")
    serializer.save()
    return serializer.data
