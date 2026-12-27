// SPDX-License-Identifier: MIT
pragma solidity 0.8.30;

import { GradientRenderer } from "../src/GradientRenderer.sol";

interface Vm {
    function deployCode(string calldata artifact) external returns (address);
    function expectRevert(bytes calldata reason) external;
    function etch(address target, bytes calldata code) external;
    function prank(address caller) external;
    function readFileBinary(string calldata path) external view returns (bytes memory);
    function toString(uint256 value) external pure returns (string memory);
    function toString(address value) external pure returns (string memory);
    function toLowercase(string calldata value) external pure returns (string memory);
    function parseJsonString(string calldata json, string calldata key)
        external
        pure
        returns (string memory);
    function replace(string calldata input, string calldata from, string calldata to)
        external
        pure
        returns (string memory);
}

abstract contract Base {
    Vm internal constant vm = Vm(address(uint160(uint256(keccak256("hevm cheat code")))));
    GradientRenderer internal renderer;

    function setUp() public virtual {
        renderer = GradientRenderer(vm.deployCode("GradientRenderer.sol:GradientRenderer"));
    }

    function same(bytes memory actual, bytes memory expected, string memory message) internal pure {
        require(
            actual.length == expected.length && keccak256(actual) == keccak256(expected), message
        );
    }

    function svg(uint256 id) internal view returns (bytes memory) {
        string memory digits = vm.toString(id + 1000);
        bytes memory suffix = bytes(digits);
        return vm.readFileBinary(
            string(bytes.concat("../gradient-svg/", suffix[1], suffix[2], suffix[3], ".svg"))
        );
    }

    function original(uint256 id) internal view returns (bytes memory) {
        return vm.readFileBinary(string.concat("../gradient-json/", vm.toString(id)));
    }
}
