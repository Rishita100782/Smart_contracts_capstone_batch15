





pragma  solidity  ^0.8.24;



import  {Strings}  from  "../Strings.sol";





library  MessageHashUtils  {

        

        function  toEthSignedMessageHash(bytes32  messageHash)  internal  pure  returns  (bytes32  digest)  {

                assembly  ("memory-safe")  {

                        mstore(0x00,  "\x19Ethereum  Signed  Message:\n32")  

                        mstore(0x1c,  messageHash)  

                        digest  :=  keccak256(0x00,  0x3c)  

                }

        }



        

        function  toEthSignedMessageHash(bytes  memory  message)  internal  pure  returns  (bytes32)  {

                return

                        keccak256(bytes.concat("\x19Ethereum  Signed  Message:\n",  bytes(Strings.toString(message.length)),  message));

        }



        

        function  toDataWithIntendedValidatorHash(address  validator,  bytes  memory  data)  internal  pure  returns  (bytes32)  {

                return  keccak256(abi.encodePacked(hex"19_00",  validator,  data));

        }



        

        function  toDataWithIntendedValidatorHash(

                address  validator,

                bytes32  messageHash

        )  internal  pure  returns  (bytes32  digest)  {

                assembly  ("memory-safe")  {

                        mstore(0x00,  hex"19_00")

                        mstore(0x02,  shl(96,  validator))

                        mstore(0x16,  messageHash)

                        digest  :=  keccak256(0x00,  0x36)

                }

        }



        

        function  toTypedDataHash(bytes32  domainSeparator,  bytes32  structHash)  internal  pure  returns  (bytes32  digest)  {

                assembly  ("memory-safe")  {

                        let  ptr  :=  mload(0x40)

                        mstore(ptr,  hex"19_01")

                        mstore(add(ptr,  0x02),  domainSeparator)

                        mstore(add(ptr,  0x22),  structHash)

                        digest  :=  keccak256(ptr,  0x42)

                }

        }

}

