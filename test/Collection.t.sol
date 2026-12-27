// SPDX-License-Identifier: MIT
pragma solidity 0.8.4;

import { Base, Vm, Gradient6529 } from "./Base.sol";

// Exercise creation inside the test so constructor changes produce a test result.
contract IssuanceTest is Base {
    function setUp() public override { }

    function test_GenesisAndLogs() public {
        vm.recordLogs();
        nft = new Gradient6529();
        Vm.Log[] memory logs = vm.getRecordedLogs();
        require(logs.length == 102);
        checkLog(logs[0], ADMIN, address(0), address(this));
        require(nft.owner() == address(this) && nft.balanceOf(FIRST) == 101);
        for (uint256 id; id <= 100; id++) {
            checkLog(logs[id + 1], TRANSFER, address(0), FIRST);
            require(uint256(logs[id + 1].topics[3]) == id);
            require(nft.ownerOf(id) == FIRST && nft.getApproved(id) == address(0));
            same(nft.tokenData(id), "");
            same(nft.tokenURI(id), "");
        }
    }
}

contract CollectionTest is Base {
    function test_IdentityAndInterfaces() public view {
        same(nft.name(), "6529 Gradient");
        same(nft.symbol(), "6529G");
        require(nft.supportsInterface(0x01ffc9a7));
        require(nft.supportsInterface(0x80ac58cd));
        require(nft.supportsInterface(0x5b5e139f));
        require(!nft.supportsInterface(0x780e9d63));
        require(!nft.supportsInterface(0x2a55205a));
        require(!nft.supportsInterface(0xffffffff));
    }

    function testFuzz_UnknownId(uint256 seed) public {
        uint256 id = seed < 101 ? seed + 101 : seed;
        vm.expectRevert("ERC721: owner query for nonexistent token");
        nft.ownerOf(id);
        vm.expectRevert("ERC721: approved query for nonexistent token");
        nft.getApproved(id);
        vm.expectRevert("ERC721Metadata: URI query for nonexistent token");
        nft.tokenURI(id);
        vm.expectRevert("Data query for nonexistent token");
        nft.tokenData(id);
        vm.expectRevert("Data set of nonexistent token");
        nft.setTokenData(id, "x");
        vm.expectRevert("ERC721: operator query for nonexistent token");
        nft.burn(id);
        vm.expectRevert("ERC721: operator query for nonexistent token");
        nft.transferFrom(FIRST, BOB, id);
    }

    function test_AllDecimalSuffixesAndReset() public {
        nft.setBaseURI("path");
        for (uint256 i; i <= 100; i++) {
            same(nft.tokenURI(i), string(abi.encodePacked("path", vm.toString(i))));
        }
        nft.setBaseURI("");
        same(nft.tokenURI(100), "");
    }

    function testFuzz_MetadataIsolation(uint8 seed, string calldata data, string calldata base)
        public
    {
        uint256 id = seed % 101;
        nft.setTokenData(id, "before");
        nft.setTokenData(id, data);
        nft.setBaseURI(base);
        vm.prank(FIRST);
        nft.transferFrom(FIRST, BOB, id);
        same(nft.tokenData(id), data);
        same(nft.tokenData((id + 1) % 101), "");
        string memory expected =
            bytes(base).length == 0 ? "" : string(abi.encodePacked(base, vm.toString(id)));
        same(nft.tokenURI(id), expected);
    }

    function test_AdminAndHolderAreSeparate() public {
        expectAs(FIRST, "Ownable: caller is not the owner");
        nft.setTokenData(0, "x");
        expectAs(FIRST, "Ownable: caller is not the owner");
        nft.setBaseURI("x");
        expectAs(FIRST, "Ownable: caller is not the owner");
        nft.transferOwnership(BOB);
        expectAs(FIRST, "Ownable: caller is not the owner");
        nft.renounceOwnership();
        vm.expectRevert("Ownable: new owner is the zero address");
        nft.transferOwnership(address(0));
        vm.expectRevert("ERC721: transfer caller is not owner nor approved");
        nft.transferFrom(FIRST, BOB, 0);
        vm.expectRevert("ERC721Burnable: caller is not owner nor approved");
        nft.burn(0);
    }

    function test_TransferAndRenounceAdministration() public {
        vm.recordLogs();
        nft.transferOwnership(BOB);
        require(nft.owner() == BOB);
        vm.expectRevert("Ownable: caller is not the owner");
        nft.setBaseURI("old/");
        vm.prank(BOB);
        nft.setBaseURI("new/");
        vm.prank(BOB);
        nft.setTokenData(0, "data");
        vm.prank(BOB);
        nft.renounceOwnership();
        Vm.Log[] memory logs = vm.getRecordedLogs();
        require(logs.length == 2);
        checkLog(logs[0], ADMIN, address(this), BOB);
        checkLog(logs[1], ADMIN, BOB, address(0));
        require(nft.owner() == address(0));
        expectAs(BOB, "Ownable: caller is not the owner");
        nft.setTokenData(0, "changed");
        expectAs(BOB, "Ownable: caller is not the owner");
        nft.setBaseURI("changed");
        vm.prank(FIRST);
        nft.transferFrom(FIRST, CAROL, 0);
        same(nft.tokenURI(0), "new/0");
        same(nft.tokenData(0), "data");
    }
}
