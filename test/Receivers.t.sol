// SPDX-License-Identifier: MIT
pragma solidity 0.8.4;

import { Base, Gradient6529 } from "./Base.sol";
import { IERC721Receiver } from "../contracts/6529Gradient.sol";

contract Receiver is IERC721Receiver {
    uint256 public mode;
    bytes32 public receipt;

    constructor(uint256 choice) {
        mode = choice;
    }

    function onERC721Received(address operator, address from, uint256 id, bytes calldata data)
        external
        override
        returns (bytes4)
    {
        Gradient6529 token = Gradient6529(msg.sender);
        require(token.ownerOf(id) == address(this) && token.getApproved(id) == address(0));
        receipt = keccak256(abi.encode(operator, from, id, data));
        if (mode == 1) return 0xffffffff;
        if (mode == 2) revert("declined");
        return this.onERC721Received.selector;
    }
}

contract ReceiversTest is Base {
    function testFuzz_SafeTransferReceipt(bytes calldata payload) public {
        Receiver receiver = new Receiver(0);
        vm.prank(FIRST);
        nft.approve(BOB, 50);
        vm.prank(BOB);
        nft.safeTransferFrom(FIRST, address(receiver), 50, payload);
        require(receiver.receipt() == keccak256(abi.encode(BOB, FIRST, uint256(50), payload)));
        require(nft.ownerOf(50) == address(receiver));
        vm.prank(FIRST);
        nft.safeTransferFrom(FIRST, address(receiver), 0);
        require(receiver.receipt() == keccak256(abi.encode(FIRST, FIRST, uint256(0), bytes(""))));
        require(nft.balanceOf(address(receiver)) == 2);
    }

    function test_ReceiverRejectionIsAtomic() public {
        vm.prank(FIRST);
        nft.approve(BOB, 50);
        for (uint256 mode = 1; mode <= 3; mode++) {
            address target = mode == 3 ? address(this) : address(new Receiver(mode));
            string memory reason =
                mode == 2 ? "declined" : "ERC721: transfer to non ERC721Receiver implementer";
            expectAs(BOB, reason);
            nft.safeTransferFrom(FIRST, target, 50);
            require(nft.ownerOf(50) == FIRST && nft.getApproved(50) == BOB);
            require(nft.balanceOf(target) == 0 && nft.balanceOf(FIRST) == 101);
            if (mode != 3) require(Receiver(target).receipt() == bytes32(0));
        }
    }
}
