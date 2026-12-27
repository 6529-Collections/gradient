// SPDX-License-Identifier: MIT
pragma solidity 0.8.30;

/// @notice Two permanently nontransferable display samples. The holder may retire either one.
/// @dev ERC-721 with ERC-5192 locks. Token IDs match the media reader's lookup keys.
contract RenderCompatibilityTest {
    error UnknownSample();
    error Nontransferable();
    error InvalidAddress();
    error NotHolder();

    event Transfer(address indexed from, address indexed to, uint256 indexed tokenId);
    event Approval(address indexed owner, address indexed approved, uint256 indexed tokenId);
    event ApprovalForAll(address indexed owner, address indexed operator, bool approved);
    event Locked(uint256 tokenId);
    event Unlocked(uint256 tokenId);

    string public constant name = "Render Compatibility Test";
    string public constant symbol = "RCTEST";
    address public immutable renderer;
    address private immutable holder;
    uint256 private active = 3;

    constructor(address reader) {
        if (reader.code.length == 0) revert InvalidAddress();
        renderer = reader;
        holder = msg.sender;
        emit Transfer(address(0), msg.sender, 49);
        emit Locked(49);
        emit Transfer(address(0), msg.sender, 50);
        emit Locked(50);
    }

    function supportsInterface(bytes4 id) external pure returns (bool) {
        return id == 0x01ffc9a7 || id == 0x80ac58cd || id == 0x5b5e139f || id == 0xb45a3c0e;
    }

    function totalSupply() public view returns (uint256) {
        return (active & 1) + (active >> 1);
    }

    function balanceOf(address account) external view returns (uint256) {
        if (account == address(0)) revert InvalidAddress();
        return account == holder ? totalSupply() : 0;
    }

    function _bit(uint256 id) private view returns (uint256 mask) {
        if (id != 49 && id != 50) revert UnknownSample();
        mask = id == 49 ? 1 : 2;
        if (active & mask == 0) revert UnknownSample();
    }

    function ownerOf(uint256 id) external view returns (address) {
        _bit(id);
        return holder;
    }

    function locked(uint256 id) external view returns (bool) {
        _bit(id);
        return true;
    }

    function burn(uint256 id) external {
        if (msg.sender != holder) revert NotHolder();
        active &= ~_bit(id);
        emit Transfer(holder, address(0), id);
    }

    function resolveMode() external pure returns (bytes32) {
        return "auto";
    }

    function tokenURI(uint256 id) external view returns (string memory) {
        _bit(id);
        return string.concat("web3://", _hex(address(this)), "/tokenJSON/", id == 49 ? "49" : "50");
    }

    function tokenJSON(uint256 id) external view returns (string memory) {
        _bit(id);
        return string.concat(
            '{"name":"',
            id == 49 ? "Static Display Test" : "Animated Display Test",
            '","description":"Nontransferable rendering test only. No collectible value.",',
            '"metadata_contract":"',
            _hex(renderer),
            '","image":"onchain:image/',
            id == 49 ? "svg+xml" : "gif",
            '"}'
        );
    }

    function contractURI() external pure returns (string memory) {
        return "data:application/json;base64,"
            "eyJuYW1lIjoiUmVuZGVyIENvbXBhdGliaWxpdHkgVGVzdCIsImRlc2NyaXB0aW9uIjoiVHdvIG5v"
            "bnRyYW5zZmVyYWJsZSBkaXNwbGF5IHRlc3RzLiBObyBjb2xsZWN0aWJsZSB2YWx1ZS4ifQ==";
    }

    function _hex(address account) private pure returns (string memory) {
        bytes16 digits = "0123456789abcdef";
        bytes memory out = new bytes(42);
        out[0] = "0";
        out[1] = "x";
        uint160 value = uint160(account);
        for (uint256 i = 41; i > 1; --i) {
            out[i] = digits[value & 15];
            value >>= 4;
        }
        return string(out);
    }

    function getApproved(uint256 id) external view returns (address) {
        _bit(id);
        return address(0);
    }

    function isApprovedForAll(address, address) external pure returns (bool) {
        return false;
    }

    function approve(address, uint256) external pure {
        revert Nontransferable();
    }

    function setApprovalForAll(address, bool) external pure {
        revert Nontransferable();
    }

    function transferFrom(address, address, uint256) external pure {
        revert Nontransferable();
    }

    function safeTransferFrom(address, address, uint256) external pure {
        revert Nontransferable();
    }

    function safeTransferFrom(address, address, uint256, bytes calldata) external pure {
        revert Nontransferable();
    }
}
