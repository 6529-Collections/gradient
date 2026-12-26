// SPDX-License-Identifier: MIT
pragma solidity 0.8.4;
import { Base, Vm } from "./Base.sol";

contract TokensTest is Base {
    function test_InvalidApprovalsAndBalances() public {
        vm.expectRevert("ERC721: balance query for the zero address");
        nft.balanceOf(address(0));
        expectAs(FIRST, "ERC721: approval to current owner");
        nft.approve(FIRST, 0);
        expectAs(FIRST, "ERC721: approve to caller");
        nft.setApprovalForAll(FIRST, true);
        expectAs(BOB, "ERC721: approve caller is not owner nor approved for all");
        nft.approve(CAROL, 0);
        vm.prank(FIRST);
        nft.approve(BOB, 0);
        expectAs(BOB, "ERC721: approve caller is not owner nor approved for all");
        nft.approve(CAROL, 0);
        vm.prank(FIRST);
        nft.approve(address(0), 0);
        expectAs(BOB, "ERC721: transfer caller is not owner nor approved");
        nft.transferFrom(FIRST, CAROL, 0);
    }

    function test_OperatorScopeAndRevocation() public {
        vm.recordLogs();
        vm.prank(FIRST);
        nft.setApprovalForAll(BOB, true);
        require(nft.isApprovedForAll(FIRST, BOB));
        vm.prank(BOB);
        nft.approve(CAROL, 9);
        vm.prank(FIRST);
        nft.setApprovalForAll(BOB, false);
        Vm.Log[] memory logs = vm.getRecordedLogs();
        require(logs.length == 3);
        checkLog(logs[0], OPERATOR, FIRST, BOB);
        require(abi.decode(logs[0].data, (bool)));
        checkLog(logs[1], APPROVAL, FIRST, CAROL);
        require(uint256(logs[1].topics[3]) == 9);
        checkLog(logs[2], OPERATOR, FIRST, BOB);
        require(!abi.decode(logs[2].data, (bool)));
        require(!nft.isApprovedForAll(FIRST, BOB));
        expectAs(BOB, "ERC721Burnable: caller is not owner nor approved");
        nft.burn(9);
        require(nft.getApproved(9) == CAROL);
        vm.prank(CAROL);
        nft.transferFrom(FIRST, BOB, 9);
        require(nft.ownerOf(9) == BOB);
    }

    function test_TransferPreconditions() public {
        expectAs(FIRST, "ERC721: transfer of token that is not own");
        nft.transferFrom(BOB, CAROL, 0);
        expectAs(FIRST, "ERC721: transfer to the zero address");
        nft.transferFrom(FIRST, address(0), 0);
        expectAs(BOB, "ERC721: transfer caller is not owner nor approved");
        nft.safeTransferFrom(FIRST, BOB, 0);
        require(nft.balanceOf(FIRST) == 101 && nft.ownerOf(0) == FIRST);
    }

    function test_SelfTransferClearsApproval() public {
        vm.prank(FIRST);
        nft.approve(BOB, 0);
        vm.prank(BOB);
        nft.transferFrom(FIRST, FIRST, 0);
        require(nft.balanceOf(FIRST) == 101 && nft.getApproved(0) == address(0));
    }

    function authorize(uint256 id, uint8 mode) internal returns (address) {
        if (mode % 3 == 0) return FIRST;
        vm.prank(FIRST);
        if (mode % 3 == 1) nft.approve(BOB, id);
        else nft.setApprovalForAll(BOB, true);
        return BOB;
    }

    function checkMove(uint256 id, address to) internal {
        Vm.Log[] memory logs = vm.getRecordedLogs();
        require(logs.length == 2);
        checkLog(logs[0], APPROVAL, FIRST, address(0));
        checkLog(logs[1], TRANSFER, FIRST, to);
        require(uint256(logs[0].topics[3]) == id && uint256(logs[1].topics[3]) == id);
        require(nft.balanceOf(FIRST) == 100);
    }

    function testFuzz_TransferAndEvents(uint8 seed, uint8 mode) public {
        uint256 id = seed % 101;
        address sender = authorize(id, mode);
        vm.recordLogs();
        vm.prank(sender);
        nft.transferFrom(FIRST, CAROL, id);
        checkMove(id, CAROL);
        require(nft.ownerOf(id) == CAROL && nft.balanceOf(CAROL) == 1);
        require(nft.getApproved(id) == address(0));
        expectAs(sender, "ERC721: transfer caller is not owner nor approved");
        nft.transferFrom(CAROL, FIRST, id);
    }

    function testFuzz_BurnAndEvents(uint8 seed, uint8 mode) public {
        uint256 id = seed % 101;
        nft.setTokenData(id, "data");
        address sender = authorize(id, mode);
        vm.recordLogs();
        vm.prank(sender);
        nft.burn(id);
        checkMove(id, address(0));
        vm.expectRevert("ERC721: owner query for nonexistent token");
        nft.ownerOf(id);
        vm.expectRevert("ERC721: approved query for nonexistent token");
        nft.getApproved(id);
        vm.expectRevert("Data query for nonexistent token");
        nft.tokenData(id);
        vm.expectRevert("Data set of nonexistent token");
        nft.setTokenData(id, "again");
        vm.expectRevert("ERC721Metadata: URI query for nonexistent token");
        nft.tokenURI(id);
        expectAs(FIRST, "ERC721: operator query for nonexistent token");
        nft.burn(id);
    }
}
