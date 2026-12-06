# top = flash::spi_controller

from typing import TypedDict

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

    s.i.rst = False
    s.i.poci = False
    s.i.req._data = "None"

    await reset(dut)

@cocotb.test()
async def simple_test(dut):
    await setup(dut)
    s = SpadeExt(dut)
    clk = dut.clk

    s.i.req._data = "Some(0xFF)"

    poci = True
    await step(dut)
    for _ in range(8):
        s.i.poci = poci
        await step(dut)
        await step(dut)
        poci = not poci

    for _ in range(2):
        await step(dut)
