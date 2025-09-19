import RegisterForm from "../components/RegisterForm";

export default function RegisterElement({setIsLoggedIn}) {
  return (
    <div>
      <RegisterForm setIsLoggedIn={setIsLoggedIn} />
    </div>
  );
}