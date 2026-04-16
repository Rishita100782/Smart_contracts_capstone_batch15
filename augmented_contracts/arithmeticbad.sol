// SPDX-License-Identifier: MIT
pragma solidity ^0.7.6; // Vulnerable to underflow (pre-0.8.0)

contract VulnerableBank {
    mapping(address => uint) public balances;

    // 1. Reentrancy Vulnerability
    function deposit() public payable {
        balances[msg.sender] += msg.value;
    }

    function withdraw() public {
        uint bal = balances[msg.sender];
        require(bal > 0);

        // External call before updating state
        (bool sent, ) = msg.sender.call{value: bal}("");
        require(sent, "Failed to send Ether");

        // State updated too late
        balances[msg.sender] = 0;
    }

    // 2. Underflow Vulnerability
    function forceWithdraw() public {
        // If balances[msg.sender] is 0, 0 - 100 wraps to a huge number
        balances[msg.sender] -= 100;
    }
}
