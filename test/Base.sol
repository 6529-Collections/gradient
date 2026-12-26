// SPDX-License-Identifier: MIT
pragma solidity 0.8.4;

import { Gradient6529 } from "../contracts/6529Gradient.sol";

// Only the Foundry cheatcodes used by the suite. Keep the original compiler.
interface Vm {
    struct Log {
        bytes32[] topics;
        bytes data;
        address emitter;
    }
    function prank(address sender) external;
    function expectRevert(bytes calldata reason) external;
    function recordLogs() external;
    function getRecordedLogs() external returns (Log[] memory);
    function toString(uint256 value) external pure returns (string memory);
}

abstract contract Base {
    Vm internal constant vm = Vm(address(uint160(uint256(keccak256("hevm cheat code")))));
    address internal constant FIRST = 0xfD22004806A6846EA67ad883356be810F0428793;
    address internal constant BOB = address(0xB0B);
    address internal constant CAROL = address(0xCA401);
    bytes32 internal constant TRANSFER = keccak256("Transfer(address,address,uint256)");
    bytes32 internal constant APPROVAL = keccak256("Approval(address,address,uint256)");
    bytes32 internal constant OPERATOR = keccak256("ApprovalForAll(address,address,bool)");
    bytes32 internal constant ADMIN = keccak256("OwnershipTransferred(address,address)");
    Gradient6529 internal nft;

    function setUp() public virtual {
        nft = new Gradient6529();
    }

    function same(string memory a, string memory b) internal pure {
        require(keccak256(bytes(a)) == keccak256(bytes(b)), "string mismatch");
    }

    function checkLog(Vm.Log memory entry, bytes32 topic, address a, address b) internal view {
        require(entry.emitter == address(nft), "emitter");
        require(entry.topics[0] == topic, "event");
        require(entry.topics[1] == bytes32(uint256(uint160(a))), "first address");
        require(entry.topics[2] == bytes32(uint256(uint160(b))), "second address");
    }

    function expectAs(address caller, string memory reason) internal {
        vm.expectRevert(bytes(reason));
        vm.prank(caller);
    }
}
