





pragma  solidity  ^0.8.24;



import  {SignerP256}  from  "./SignerP256.sol";

import  {WebAuthn}  from  "../WebAuthn.sol";





abstract  contract  SignerWebAuthn  is  SignerP256  {

        

        function  _rawSignatureValidation(

                bytes32  hash,

                bytes  calldata  signature

        )  internal  view  virtual  override  returns  (bool)  {

                (bytes32  qx,  bytes32  qy)  =  signer();

                (bool  decodeSuccess,  WebAuthn.WebAuthnAuth  calldata  auth)  =  WebAuthn.tryDecodeAuth(signature);



                return

                        decodeSuccess

                                ?  WebAuthn.verify(abi.encodePacked(hash),  auth,  qx,  qy)

                                :  super._rawSignatureValidation(hash,  signature);

        }

}

