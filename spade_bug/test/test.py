# top = transfer_4::transfer_4

import enum
import json

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import ReadOnly, RisingEdge
from spade import SpadeExt


async def settle():
    """
    Wait for the current cycle to propagate, can sample outputs after this
    """

    await ReadOnly()


async def advance(dut):
    """
    Cross the clock edge. Drive DUT inputs after this returns.
    """

    await RisingEdge(dut.clk)


async def step(dut):
    """
    Settle then advance, without sampling in between.
    """

    await settle()
    await advance(dut)

async def reset(dut):
    s = SpadeExt(dut)
    s.i.rst = True
    await step(dut)
    s.i.rst = False

async def setup(dut):
    s = SpadeExt(dut)
    clk = dut.clk

    # 1. Start 10 MHz clock (100 ns period)
    cocotb.start_soon(Clock(clk, 100, unit="ns").start())

    s.i.idle_out = True
    s.i.input = True
    s.i.in_fifo.full = False
    s.i.out.read = "None"
    s.i.out.num_elements = 0

    await reset(dut)

@cocotb.test()
async def simple_test(dut):
    await setup(dut)
    s = SpadeExt(dut)

    transfers = [
        (
            [False, False, True, True],
            [True, True, True, False],
        ),
        (
            [False, False, True, True],
            [True, True, True, False],
        ),
        (
            [False, False, True, True],
            [True, True, True, False],
        ),
        (
            [False, False, True, True],
            [True, True, True, False],
        ),
        (
            [False, False, True, True],
            [True, True, True, False],
        ),
        (
            [False, False, True, True],
            [True, True, True, False],
        ),
        (
            [False, False, True, True],
            [True, True, True, True],
        ),
        (
            [False, False, True, True],
            [True, True, True, False],
        ),
    ]

    prev_poci = True
    for (clk, poci) in transfers:
        for (i, current_poci) in enumerate(poci):
            s.i.input = prev_poci
            if i == 0:
                s.i.out.read = f"Some({json.dumps(clk)})"
                s.i.out.num_elements = 1
            else:
                s.i.out.read = "None"
                s.i.out.num_elements = 0
            await step(dut)
            prev_poci = current_poci
    s.i.input = prev_poci
    await step(dut)
