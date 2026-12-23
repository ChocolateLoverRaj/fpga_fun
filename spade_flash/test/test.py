# top = flash_bit::flash_bit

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

    s.i.io_i = "[Some(true); 4]"
    s.i.req._payload = "None"
    s.o.is_ready = True

    await reset(dut)

@cocotb.test()
async def single_request(dut):
    await setup(dut)
    s = SpadeExt(dut)

    s.i.req._payload = "Some([Some(true), None, None, None])"
    s.i.req.is_ready.assert_eq(True)
    await settle()
    s.i.sclk.assert_eq(True)
    s.i.io_o.assert_eq("[None, None, None, None]")
    await advance(dut)


    s.i.req._payload = "None"
    s.i.io_i = "[None, Some(false), Some(true), Some(true)]"
    await settle()
    s.i.io_o.assert_eq("[Some(true), None, None, None]")
    s.i.sclk.assert_eq(False)
    await advance(dut)

    await settle()
    s.i.io_o.assert_eq("[Some(true), None, None, None]")
    s.i.sclk.assert_eq(True)
    await advance(dut)

    s.i.io_i = "[Some(true); 4]"

    await step(dut)
    await step(dut)

    await step(dut)
