"""
Backward-compatible shim that exposes Phase B helpers from the new package.
"""
from tax_tool.api.phase_b import execute_json_logic, phase_b_bp, register_phase_b_routes

__all__ = ["execute_json_logic", "phase_b_bp", "register_phase_b_routes"]
