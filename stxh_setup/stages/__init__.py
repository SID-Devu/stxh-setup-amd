"""Stage registry -- maps stage numbers to callables."""

from __future__ import annotations

from stxh_setup.stages.s1_system import stage_1
from stxh_setup.stages.s2_copy import stage_2
from stxh_setup.stages.s3_rocm import stage_3
from stxh_setup.stages.s4_migraphx import stage_4
from stxh_setup.stages.s5_swap import stage_5
from stxh_setup.stages.s6_grub import stage_6
from stxh_setup.stages.s7_python import stage_7
from stxh_setup.stages.s8_ort import stage_8

STAGES: dict[int, callable] = {
    1: stage_1,
    2: stage_2,
    3: stage_3,
    4: stage_4,
    5: stage_5,
    6: stage_6,
    7: stage_7,
    8: stage_8,
}
