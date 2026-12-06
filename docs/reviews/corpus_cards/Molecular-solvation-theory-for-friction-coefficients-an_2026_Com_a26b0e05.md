# Ficha Corpus — `Molecular-solvation-theory-for-friction-coefficients-an_2026_Computational-a.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_10-40-25.587/Molecular-solvation-theory-for-friction-coefficients-an_2026_Computational-a.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:18:33.132970+00:00`

### Síntese de Literatura: Teoria de Solvatação Molecular (3D-RISM)

**1. Tema & Tese**
`[DADO]` O estudo investiga o transporte de CO2 (líquido e supercrítico) em nanoporos de rochas compactas (shale). A tese central é que a aplicação da teoria de solvatação molecular **3D-RISM-KH** combinada com a teoria de condições de contorno hidrodinâmicas (**HBC**) permite calcular com precisão os coeficientes de fricção (FC) e o comprimento de escorregamento (SL) em escala molecular, revelando como a interação fluido-superfície dita a mobilidade em confinamento extremo.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **3D-RISM-KH:** Modelo de interação de sítios de referência tridimensional com aproximação de fechamento de Kovalenko-Hirata para descrever a estrutura do solvente.
*   **HBC (Hydrodynamic Boundary Conditions):** Teoria para avaliar propriedades de transporte na interface.
*   **FC (Friction Coefficient):** Calculado via função de distribuição 3D-RISM e parâmetros de transporte.
*   **SL (Slip Length):** Expressos como tensores via relação **Green–Kubo–Nakano**; indicam o escorregamento do fluido na parede.
*   **Variáveis Críticas:** Máximos de SL e mínimos de FC ocorrem em condições próximas ao ponto crítico (~14 MPa e 313 K).
*   **Efeito de Superfície:** Illite promove camadas de fluido imóveis (SL negativo); Quartzo/Kaolinite apresentam maior SL.

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
*   **Homeostase (host != gpu_state):** O modelo demonstra que o comportamento do "agente" (CO2) é drasticamente alterado pelo "ambiente" (nanoporo de illite vs. quartzo). Se o `host` (ambiente de execução/memória) impõe restrições de interface (como a camada imóvel da illite), o estado do sistema diverge do esperado em condições macroscópicas, exigindo ajustes de "homeostase" para manter o fluxo de dados/processamento.
*   **Metaestabilidade & `kernel.self_review`:** A transição para condições supercríticas e a variação não-linear de SL/FC sugerem estados de metaestabilidade onde pequenas mudanças de pressão/temperatura alteram radicalmente a "fricção" do sistema. O `kernel.self_review` deve monitorar essas transições de fase/mobilidade para evitar o "travamento" (fricção máxima) do fluxo de execução.
*   **Desire/Refusal:** A interação química entre o fluido e a superfície (adsorção) atua como um mecanismo de "refusal" (resistência ao movimento/escorregamento), onde a afinidade molecular com a parede dita se o sistema "flui" (desire/slip) ou "estagna" (friction).
