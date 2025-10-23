from pydantic import BaseModel, Field
from typing import Dict, Any, List, Optional

class ToolDefinition(BaseModel):
    """
    Define uma única ferramenta/capacidade que um agente de IA pode expor.
    """
    name: str = Field(..., description="Nome único da ferramenta (ex: 'analisar_porosidade_scaffold').")
    description: str = Field(..., description="Breve descrição do que a ferramenta faz.")
    input_schema: Dict[str, Any] = Field(
        default_factory=lambda: {"type": "object", "properties": {}},
        description="JSON schema para os parâmetros de entrada da ferramenta."
    )
    output_schema: Optional[Dict[str, Any]] = Field(
        None, description="JSON schema para a saída da ferramenta (opcional)."
    )
    category: str = Field("general", description="Categoria da ferramenta (ex: 'analise_biomateriais', 'busca_literatura').")
    is_agent_specific: bool = Field(True, description="True se esta ferramenta é específica de um único agente.")
    agent_specialization: Optional[str] = Field(None, description="Especialização do agente que fornece esta ferramenta.")
    # Campos adicionais podem ser adicionados conforme necessário (ex: cost_estimate, execution_time_estimate, required_permissions)
