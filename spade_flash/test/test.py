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
    s.o.is_ready = False

    await reset(dut)

@cocotb.test()
async def single_request(dut):
    await setup(dut)
    s = SpadeExt(dut)

    byte = 0x35

    def io_i_from_bool(bit: bool) -> str:
        b = "true" if bit else "false"
        return f"[Some({b}), None, None, None]"

    def io_i(byte: int, index: int) -> str:
         return io_i_from_bool(byte & (1 << index) != 0)

    def payload_from_bool(bit: bool) -> str:
        b = "true" if bit else "false"
        return f"Some([Some({b}), None, None, None])"

    def payload(byte: int, index: int) -> str:
        return payload_from_bool(byte & (1 << index) != 0)

    async def test_cycle(
        req_payload: str,
        io_i: str,
        res_is_ready: bool,
        expected_req_is_ready: bool,
        expected_sclk: bool,
        expected_io_o: str,
        expected_res: str,
    ):
        s.i.req._payload = req_payload
        s.i.io_i = io_i
        s.o.is_ready = res_is_ready
        await settle()
        s.i.req.is_ready.assert_eq(expected_req_is_ready)
        s.i.sclk.assert_eq(expected_sclk)
        s.i.io_o.assert_eq(expected_io_o)
        s.o._payload.assert_eq(expected_res)
        await advance(dut)

    io_i_d = "[Some(true); 4]"
    io_i_t = "[None, Some(true), Some(true), Some(true)]"
    res_some = f"Some({io_i_t})"

    await test_cycle(payload(byte, 7), io_i_d, True, True, True, "[None; 4]", "None")
    await test_cycle(payload(byte, 6), io_i_t, True, False, False, io_i(byte, 7), "None")
    await test_cycle(payload(byte, 6), io_i_t, True, True, True, io_i(byte, 7), "None")
    await test_cycle(payload(byte, 5), io_i_t, True, False, False, io_i(byte, 6), "None")
    await test_cycle(payload(byte, 5), io_i_t, True, True, True, io_i(byte, 6), res_some)
    await test_cycle(payload(byte, 4), io_i_t, True, False, False, io_i(byte, 5), "None")
    await test_cycle(payload(byte, 4), io_i_t, True, True, True, io_i(byte, 5), res_some)
    await test_cycle(payload(byte, 3), io_i_t, True, False, False, io_i(byte, 4), "None")
    await test_cycle(payload(byte, 3), io_i_t, True, True, True, io_i(byte, 4), res_some)
    await test_cycle(payload(byte, 2), io_i_t, True, False, False, io_i(byte, 3), "None")
    await test_cycle(payload(byte, 2), io_i_t, True, True, True, io_i(byte, 3), res_some)
    await test_cycle(payload(byte, 1), io_i_t, True, False, False, io_i(byte, 2), "None")
    await test_cycle(payload(byte, 1), io_i_t, True, True, True, io_i(byte, 2), res_some)
    await test_cycle(payload(byte, 0), io_i_t, True, False, False, io_i(byte, 1), "None")
    await test_cycle(payload(byte, 0), io_i_t, True, True, True, io_i(byte, 1), res_some)
    await test_cycle("None", io_i_t, True, False, False, io_i(byte, 0), "None")
    await test_cycle("None", io_i_t, True, True, True, io_i(byte, 0), res_some)
    await test_cycle("None", io_i_d, True, True, True, "[None; 4]", "None")
    await test_cycle("None", io_i_d, True, True, True, "[None; 4]", res_some)

# @cocotb.test()
async def _single_request(dut):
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
